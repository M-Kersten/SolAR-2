"""Wubbo's Worlds, episode "What does a comet smell like?": every line, in both languages.
(id, who, Dutch, English). Words in [brackets] are for the voice, not for the subtitles."""
TITLE = dict(nl="Wubbo's Werelden", en="Wubbo's Worlds")
EPISODE = dict(nl="Waar ruikt een komeet naar?", en="What does a comet smell like?")

SONG = dict(
    verse1=dict(nl=["Ting! Daar gaat de deur weer open,", "elke keer een ander mens!", "Kom maar binnen, kom maar kijken", "met je allerraarste wens!",
                    "Groot of klein of heet of ijzig,", "alle werelden te zien!", "Maar we sturen eerst de koffer,", "want dat scheelt een bult misschien!"],
                en=["Ding! The door is swinging open,", "someone new is coming in!", "What's the strangest thing you wish for?", "Tell me, and we can begin!",
                    "Big or little, hot or freezing,", "I have worlds on every shelf!", "But we send the suitcase first, so", "you don't get squashed flat yourself!"]),
    chorus1=dict(nl=["Eerst de koffer!", "Eerst de koffer!", "Komt hij heel terug? Dan wij!", "Wubbo's Werelden! Kom erbij!"],
                 en=["Suitcase first!", "Suitcase first!", "If it's whole, then we go too:", "Wubbo's Worlds! They're here for you!"]),
    verse2=dict(nl=["Ver van hier is alles ijskoud,", "bij de zon begint het feest:", "gas en stof, die vliegen weg, en", "stinken harder dan een beest!"],
                en=["Far away it's cold and quiet,", "near the Sun it starts to steam:", "gas and dust go flying off it", "in a long and stinky stream!"]),
    chorus2=dict(nl=["Eerst de koffer!", "Eerst de koffer!", "'t Is geen vuur, het is een geur:", "neus dicht, mensen! Open die deur!"],
                 en=["Suitcase first!", "Suitcase first!", "It's not fire, it's a smell:", "hold your nose and ring the bell!"]),
)

LINES = [
    # 1 a nose comes in
    ("a1", "Odette", "[sniffs] Hout... [sniffs] Stof... [sniffs] Oude koffers...", "[sniffs] Wood... [sniffs] Dust... [sniffs] Old suitcases..."),
    ("a2", "Odette", "[sniffs] En... [puzzled] machineolie?", "[sniffs] And... [puzzled] machine oil?"),
    ("a3", "Wubbo", "Dat ben ik! Welkom bij Wubbo's Werelden!", "That's me! Welcome to Wubbo's Worlds!"),
    ("a4", "Odette", "[grand, proud] Odette. Ik maak parfum. En ik heb de beste neus van het land.", "[grand, proud] Odette. I make perfume. And I have the best nose in the country."),
    ("a5", "Wubbo", "En welke wereld zoekt die neus?", "And which world is that nose looking for?"),
    ("a6", "Odette", "[bored, sighs] Ik heb álles al geroken. Rozen. Regen. Natte hond.", "[bored, sighs] I have smelled everything. Roses. Rain. Wet dog."),
    ("a7", "Odette", "[dreamy, dramatic] Ik wil een geur die nog níémand heeft geroken.", "[dreamy, dramatic] I want a smell that nobody has ever smelled."),
    ("a8", "Wubbo", "Een geur uit een andere wereld? Die heb ik!", "A smell from another world? I've got one!"),
    # 2 suitcase first
    ("b1", "Wubbo", "Een komeet! Een bal van vuur, met een staart van vlammen. Ruikt naar kampvuur. Staat in de folder!", "A comet! A ball of fire, with a tail of flames. Smells like a campfire. It says so in the brochure!"),
    ("b2", "Odette", "[enchanted] Kampvuur... uit de ruimte!", "[enchanted] A campfire... from space!"),
    ("b3", "Odette", "[suspicious] Ben je er zelf geweest?", "[suspicious] Have you been there yourself?"),
    ("b4", "Wubbo", "O, kijk eens hoe laat het is! Wat gaat er altijd eerst?", "Oh, look at the time! What always goes first?"),
    ("b5", "All", "Eerst de koffer!", "Suitcase first!"),
    ("b6", "Odette", "Een leeg flesje, voor de geur. En een marshmallow.", "An empty bottle, for the smell. And a marshmallow."),
    ("b7", "Wubbo", "Een marshmallow?", "A marshmallow?"),
    ("b8", "Odette", "[matter-of-fact] Het is toch een kampvuur?", "[matter-of-fact] Well, it's a campfire, isn't it?"),
    ("c1", "Wubbo", "Wat denk jij? Hoe komt die marshmallow terug? Bruin? Zwart? Of heel anders?", "What do you think? How will that marshmallow come back? Brown? Black? Or something else?"),
    # 3 it comes back
    ("d1", "Odette", "[yelps] Au, heet! [surprised] Nee... kóúd!", "[yelps] Ow, hot! [surprised] No... cold!"),
    ("d2", "Odette", "[astonished] Hij is bevroren.", "[astonished] It's frozen."),
    ("d3", "Wubbo", "Bevroren? In een vuur?", "Frozen? In a fire?"),
    ("d4", "Odette", "[curious] En dit lag erbij. Is dat steenkool?", "[curious] And this was in there too. Is that coal?"),
    ("d5", "Wubbo", "Stukje komeet. Zeventig graden onder nul. Het is ijs! Vies, zwart ijs, vol stof!", "Piece of comet. Seventy degrees below zero. It's ice! Dirty black ice, full of dust!"),
    ("d6", "Wubbo", "Dan klopt mijn folder niet. Een komeet staat helemaal niet in brand!", "Then my brochure is wrong. A comet isn't on fire at all!"),
    ("d7", "Odette", "[long deep sniff] [disappointed] Niets. Het ruikt naar... níéts!", "[long deep sniff] [disappointed] Nothing. It smells of... nothing!"),
    ("d8", "Wubbo", "En als het geen vuur is... wat is die staart dan?", "And if it isn't fire... then what is that tail?"),
    # 4 a nose for comets
    ("e1", "Wubbo", "Dat weet ik niet. Maar ik ken iemand met een neus voor kometen!", "I don't know. But I know somebody with a nose for comets!"),
    ("e2", "Rosetta", "[cheerful] Hallo, met Rosetta! Ik woon op een komeet. Nummer zevenenzestig!", "[cheerful] Hello, Rosetta here! I live on a comet. Number sixty-seven!"),
    ("e3", "Odette", "[in awe] Wat een práchtige neus!", "[in awe] What a magnificent nose!"),
    ("e4", "Rosetta", "[flattered] Dank je! Die van jou mag er ook zijn.", "[flattered] Oh, thank you! Yours isn't bad either."),
    ("e5", "Odette", "[sad] Mijn stukje komeet ruikt naar niets.", "[sad] My piece of comet smells of nothing."),
    ("e6", "Rosetta", "Logisch, het is bevroren! Ver van de zon is een komeet koud en stil. Geen geur. Geen staart.", "Of course, it's frozen! Far from the Sun, a comet is cold and quiet. No smell. No tail."),
    ("e7", "Odette", "[curious] En dicht bij de zon?", "[curious] And close to the Sun?"),
    ("e8", "Rosetta", "[mischievous] Probeer het maar. Maar eh... doe eerst een raam open.", "[mischievous] Try it. But, er... open a window first."),
    ("e9", "Odette", "[puzzled] Een raam? Waarom?", "[puzzled] A window? Why?"),
    ("e10", "Rosetta", "[laughs] Het went vanzelf! Doei!", "[laughs] You'll get used to it! Bye!"),
    # 5 the Sun
    ("f1", "Wubbo", "Ik ben de zon!", "I am the Sun!"),
    ("f2", "Odette", "[amazed] Kijk! Hij krijgt een staart!", "[amazed] Look! It's growing a tail!"),
    ("f3", "Odette", "[sniffs] [horrified, shouts] Rotte eieren!", "[sniffs] [horrified, shouts] Rotten eggs!"),
    ("f4", "Odette", "[sniffs] [disgusted, shouts] Paardenplas!", "[sniffs] [disgusted, shouts] Horse pee!"),
    ("f5", "Odette", "[sniffs] [disgusted, shouts] Azijn!", "[sniffs] [choking] And... vinegar!"),
    ("f6", "Wubbo", "Wat? Wat is er?", "What? What is it?"),
    ("f7", "Odette", "[panicking, shouts] Waarom komt hij steeds achter mij aan?", "[panicking, shouts] Why does it keep following me?"),
    ("f8", "Wubbo", "Een staart wijst altijd van de zon af! En de zon...", "A tail always points away from the Sun! And the Sun..."),
    ("f9", "Wubbo", "O. Dat ben ik.", "Oh. That's me."),
    # 6 what is a smell?
    ("g1", "Wubbo", "Maar net rook je helemaal niets!", "But a minute ago you smelled nothing at all!"),
    ("g2", "Odette", "[out of breath] Wubbo... weet jij wat een geur is?", "[out of breath] Wubbo... do you know what a smell is?"),
    ("g3", "Wubbo", "Nee. Ik heb geen neus.", "No. I haven't got a nose."),
    ("g4", "Odette", "[warm, tender] Een geur is een piepklein stukje van het ding zelf. Het vliegt zó je neus in.", "[warm, tender] A smell is a teeny-tiny piece of the thing itself. It flies right up your nose."),
    ("g5", "Odette", "[warm] Is het bevroren, dan zitten die stukjes vast. Maar maak je het warm...", "[warm] When it's frozen, those pieces are stuck. But warm it up..."),
    ("g6", "Wubbo", "Dan vliegen ze weg!", "And they fly away!"),
    ("g7", "Odette", "[delighted] En dan ruik ik ze!", "[delighted] And then I can smell them!"),
    ("g8", "Wubbo", "Wacht eens. En in de ruimte... is dát de staart!", "Wait a minute. And out in space... that is the tail!"),
    ("g9", "Wubbo", "De zon maakt het ijs warm. Gas en stof vliegen weg, miljoenen kilometers ver!", "The Sun warms the ice. Gas and dust fly away, for millions of kilometres!"),
    ("g10", "Odette", "[whispering, amazed] Geen vuur...", "[whispering, amazed] It isn't fire..."),
    ("g11", "Both", "[joyful] Maar geur!", "[joyful] It's a stink!"),
    ("g12", "Odette", "[slowly, worried] Dus er zit nu een stukje komeet... in mijn neus?", "[slowly, worried] So right now there's a piece of comet... up my nose?"),
    ("g13", "Wubbo", "Een stukje komeet. In jóúw neus!", "A piece of comet. Up your nose!"),
    # 7 the oldest smell
    ("h1", "Odette", "[disgusted] Het is verschrikkelijk. Het is afschuwelijk. Het is...", "[disgusted] It's horrible. It's dreadful. It's..."),
    ("h2", "Odette", "[ecstatic, shouts] Gewéldig! [happy] Zoiets nieuws heb ik nog nooit geroken!", "[ecstatic, shouts] Wonderful! [happy] I have never smelled anything so new!"),
    ("h3", "Wubbo", "Nieuw? Hier staat: ruim vierenhalf miljard jaar oud. Dit ijs is ouder dan de aarde!", "New? It says here: more than four and a half billion years old. This ice is older than the Earth!"),
    ("h4", "Odette", "[whispers, in awe] De oudste geur die er is.", "[whispers, in awe] The oldest smell there is."),
    ("h5", "Odette", "[grand] Ik noem hem... Nummer Zevenenzestig!", "[grand] I shall call it... Number Sixty-Seven!"),
    ("h6", "Visitor", "[friendly] Goedemid... [sniffs] [disgusted] O nee.", "[friendly] Good after... [sniffs] [disgusted] Oh no."),
    ("h7", "Odette", "[cheerful] Dag, lieve Wubbo!", "[cheerful] Goodbye, dear Wubbo!"),
    # 8 for you
    ("i1", "Wubbo", "Ik heb geen neus. Wil jij de mijne zijn?", "I haven't got a nose. Will you be mine?"),
    ("i2", "Wubbo", "Leg een stukje sinaasappelschil in de vriezer. Ruik er morgen aan. Maak het dan warm in je handen, en ruik nog een keer.", "Put a piece of orange peel in the freezer. Smell it tomorrow. Then warm it up in your hands, and smell it again."),
    ("i3", "Wubbo", "Wat ruik je? Vertel het aan iemand!", "What do you smell? Tell somebody!"),
    ("i4", "Wubbo", "Welkom bij Wubbo's Werelden!", "Welcome to Wubbo's Worlds!"),
]
if __name__ == "__main__":
    import re
    for k, l in ((2, "nl"), (3, "en")):
        t = [re.sub(r"\[[^]]*\]\s*", "", x[k]) for x in LINES]
        print(l, len(t), "lines", sum(len(x.split()) for x in t), "words", sum(len(x) for x in t), "letters", {w: sum(len(x[k]) for x in LINES if x[1] == w) for w in dict.fromkeys(x[1] for x in LINES)})
