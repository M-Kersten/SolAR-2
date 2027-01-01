"""sounds.py   music without voices and all sound effects of the episode. What exists already is left alone."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from eleven import call
BAND = "ukulele, upright bass, brushed drums, glockenspiel, toy piano, muted trumpet, clarinet"
MUSIC = dict(
 shop=(64000, f"Instrumental underscore for a children's puppet show, plays softly under talking. A cosy odd little travel agency. Light and sparse: plucked ukulele, pizzicato strings, soft brushes, a few glockenspiel notes, playful clarinet. 104 BPM, C major, warm, curious, a small smile. Even loudness, no big changes, no ending."),
 wonder=(40000, "Instrumental underscore for a children's puppet show: a mystery that nobody understands yet. Celesta, vibraphone, quiet pizzicato double bass, breathy flute, light shaker. 92 BPM, A minor with sudden sunny chords, curious and tiptoeing, funny not scary. Sparse, leaves room for talking, even loudness."),
 think=(9000, "Short thinking music of a children's quiz: woodblock tick tock, pizzicato strings, one cheeky bassoon, a tiny rising question at the very end. 120 BPM, playful."),
 call=(48000, "Instrumental retro space age lounge for a children's puppet show: a phone call with somebody very far away. Soft bossa nova, vibraphone, small organ, a friendly theremin, brushed drums, upright bass. 112 BPM, F major, light, dreamy and funny. Sparse, leaves room for talking, even loudness."),
 chase=(34000, f"Instrumental comic chase for a children's puppet show: two friends run circles around a counter because something smells terrible. Starts sneaky with tuba and bassoon, then quickly faster: xylophone, clarinet, snare with brushes, pizzicato strings, muted trumpet with wah wah. 152 BPM, cheeky slapstick, stops suddenly."),
 space=(44000, "Instrumental for a children's film about space: a moment of wonder. Starts very quiet with celesta and one held string note, then harp, warm strings and soft wordless choir open up wide at twelve seconds, glittering glockenspiel, then calm again. 80 BPM, C major, big and gentle, like seeing the stars for the first time."))
FX = dict(
 doorbell=(2.0, "a small brass bell on a spring above a shop door jingles brightly, close and dry"), dooropen=(1.6, "an old wooden shop door opens slowly with one short funny creak"), doorclose=(1.0, "a wooden shop door closes gently, click of the latch"),
 ting=(2.5, "loud bright reception desk bell, ding, one hit, long ringing tail"), sniff=(1.4, "somebody sniffs the air three quick times, curious, close microphone, no voice"), sniffone=(1.0, "one short curious sniff through the nose, close microphone, no voice"), snifflong=(2.2, "one very long deep sniff in through the nose, close microphone, no voice"),
 steps=(3.0, "light quick footsteps of small ladies boots on a wooden floor, indoors, close"), servo=(.8, "a tiny toy robot moves its arm, short soft friendly servo whirr"), zip=(.8, "small friendly robot zips past, quick light airy whoosh with a hum"),
 bulbs=(1.8, "a row of old theatre light bulbs switches on one after another, quick soft electric clicks, warm"), pop=(.6, "one round soft cartoon pop, like a cork"), casedown=(1.2, "a leather suitcase is put down on a wooden counter with a thump, metal latches rattle"), caseopen=(1.2, "two metal latches of an old suitcase click open and the lid creaks up"),
 caseshut=(1.0, "the lid of an old suitcase shuts and two metal latches snap"), launch=(3.0, "cartoon: a suitcase shakes and rattles, then shoots up into the sky with a whoosh and a twinkle"), fall=(2.4, "cartoon: something falls from very high with a whistle that goes lower and lower"), thud=(1.5, "loud heavy suitcase crashes down on a wooden table, big low boom, impact"),
 ice=(2.5, "thin ice crackles and freezes over, delicate cold crystals, close"), tok=(1.0, "knocking twice on a wooden table with a small hard frozen thing, tok tok, dry"), paper=(1.0, "a paper brochure is flapped open, close"), tvon=(2.2, "an old television is switched on with a heavy click, then static hiss and a short tuning whistle"),
 tvoff=(1.0, "an old television is switched off, a click and a short falling zap"), lamp=(1.6, "a big theatre spotlight is switched on with one heavy clunk and an electric hum"), lampoff=(.8, "a big theatre spotlight is switched off with one heavy clunk"), hiss=(6.0, "ice slowly turns into vapour, soft steady hiss of steam with tiny crackles"),
 stink=(1.6, "a funny wobbly cartoon stink cloud whooshes past, no voice"), wilt=(1.8, "a slide whistle goes down slowly, sad and funny"), whoosh=(.8, "one quick soft whoosh"), claps=(1.2, "a small group of children claps exactly twice, clap clap, dry studio"), tick=(5.0, "an old wall clock ticks loudly, slow and steady, close"),
 cosmos=(9.0, "outer space: soft deep airy wind with a light shimmer of crystal particles, calm, no music"), boing=(.8, "one cartoon spring boing"), sparkle=(1.8, "light magical glockenspiel and chimes run upwards"), peg=(.6, "a wooden clothes peg snaps shut"), rattle=(1.4, "a leather suitcase shakes and rattles on a wooden counter"), pour=(1.0, "a glass bottle stopper is pushed into a small glass bottle, clink"), fanfare=(2.6, "a tiny happy toy trumpet and drum fanfare, ta-da"), rustle=(1.2, "leaves of a plant droop and rustle softly"), street=(6.0, "quiet friendly street outside a small shop in the morning, birds, a bicycle bell far away"))
def music(n):
    ms, p = MUSIC[n]; f = f"music/{n}.mp3"
    if os.path.exists(f): return n, 0
    for i in range(6):
        try: return n, call("POST", "/v1/music", {"output_format": "mp3_48000_192"}, dict(prompt=p, music_length_ms=ms, model_id="music_v2_5", force_instrumental=True), out=f, seconds=500)
        except RuntimeError as e: print(n, str(e)[:260], flush=True); time.sleep(6 + 6 * i)
    return n, -1
def effect(n):
    s, p = FX[n]; f = f"fx/{n}.mp3"
    if os.path.exists(f): return n, 0
    for i in range(6):
        try: return n, call("POST", "/v1/sound-generation", {"output_format": "mp3_44100_128"}, dict(text=p, duration_seconds=s, prompt_influence=.55), out=f, seconds=200)
        except RuntimeError as e: print(n, str(e)[:260], flush=True); time.sleep(4 + 5 * i)
    return n, -1
if __name__ == "__main__":
    total = 0
    with ThreadPoolExecutor(2) as a, ThreadPoolExecutor(3) as b:
        for r in list(a.map(music, MUSIC)) + list(b.map(effect, FX)): total += max(r[1], 0); print(*r, flush=True)
    print("credits", total)
