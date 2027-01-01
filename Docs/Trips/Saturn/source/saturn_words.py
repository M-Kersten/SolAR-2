"""All new words of Saturn, in English and Dutch.   python3 saturn_words.py OUT.tsv   checks them, and writes the lines for the build script in Unity."""
import sys

SAID = {  # Name of the line: English, Dutch, how Wubbo says it
    "Waves_Invitation": ("See that dark line in the rings? Shall we have a look?", "Zie je die donkere streep in de ringen? Gaan we kijken?", "[curious, eager]"),
    "Waves_Welcome": ("A little moon! It pulls waves through the ice. Take the board!", "Een maantje! Het trekt golven door het ijs. Pak de plank!", "[amazed, eager]"),
    "Waves_Again": ("Look, your track is still in the ring!", "Kijk, jouw spoor zit nog in de ring!", "[delighted]"),
    "Waves_Wave": ("Here comes the wave! Lean to the side, and we turn.", "Daar komt de golf! Leun opzij, dan sturen we.", "[excited, laughing]"),
    "Waves_Hand": ("Hold your hand in the ice!", "Hou je hand eens in het ijs!", "[daring, laughing]"),
    "Waves_Tunnel": ("Woohoo! A tunnel of ice!", "Joehoe! Een tunnel van ijs!", "[cheering]"),
    "Waves_Moon": ("That moon is only 8 kilometres, and it pulls this whole wave!", "Dat maantje is maar 8 kilometer, en het trekt deze hele golf!", "[impressed, excited]"),
    "Waves_Fact": ("Everything here goes 60,000 kilometres an hour. And so do we!", "Alles vliegt hier 60.000 kilometer per uur. En wij dus ook!", "[amazed, proud]"),
    "Waves_More": ("The wave follows the moon. The ice only goes up and down!", "De golf volgt de maan. Het ijs gaat alleen op en neer!", "[clever, happy]"),
    "Enceladus_Invitation": ("That white dot is Enceladus, as white as snow. Shall we land?", "Dat witte stipje is Enceladus, zo wit als sneeuw. Landen we er?", "[curious, eager]"),
    "Enceladus_Welcome": ("Fountains, out of the snow! Take a snowball, and throw it up.", "Fonteinen, uit de sneeuw! Pak een sneeuwbal, en gooi hem omhoog.", "[amazed, playful]"),
    "Enceladus_High": ("So high! Everything weighs almost nothing here.", "Wat hoog! Alles weegt hier bijna niets.", "[impressed]"),
    "Enceladus_Back": ("Hey! It came back!", "Hé! Hij komt terug!", "[startled, laughing]"),
    "Enceladus_Fact": ("The fountains are much faster. Some of that ice never comes back!", "De fonteinen zijn veel sneller. Een deel komt nooit meer terug!", "[impressed]"),
    "Enceladus_More": ("That ice becomes a ring. One little moon makes a whole ring!", "Dat ijs wordt een ring. Eén maantje maakt een hele ring!", "[amazed, proud]"),
    "Titan_Invitation": ("That orange ball is Titan. It even has rain! Shall we go?", "Die oranje bol is Titan. Het regent er zelfs! Zullen we gaan?", "[curious, eager]"),
    "Titan_Welcome": ("I put on wings! Now flap your arms, and I fly.", "Ik doe vleugels aan! Fladder met je armen, dan vlieg ik.", "[playful, excited]"),
    "Titan_Fly": ("I fly! And my motor is off!", "Ik vlieg! En mijn motor is uit!", "[cheering]"),
    "Titan_Fact": ("Thick air, and you weigh little: with wings you could fly here!", "Dikke lucht, en je weegt weinig: met vleugels kon jij hier vliegen!", "[impressed]"),
    "Titan_Rain": ("It rains methane. That's the gas that people cook on!", "Het regent methaan. Dat is het gas waar mensen op koken!", "[amused, amazed]"),
    "Titan_More": ("That's the real Huygens! It has been standing here since 2005.", "Dat is de echte Huygens! Sinds 2005 staat hij hier.", "[softly, proud]"),
    "Iapetus_Invitation": ("That moon is half black, half white. Shall we see why?", "Die maan is half zwart, half wit. Zullen we kijken waarom?", "[curious]"),
    "Iapetus_Welcome": ("Black dust, white ice! Sprinkle some dust on the ice.", "Zwart stof, wit ijs! Strooi eens wat stof op het ijs.", "[curious, playful]"),
    "Iapetus_Warm": ("Look, your spot grows! Black gets warm in the Sun.", "Kijk, jouw vlek groeit! Zwart wordt warm in de zon.", "[amazed]"),
    "Iapetus_Fact": ("The warm ice flies away, and lands where it is cold.", "Het warme ijs vervliegt, en landt weer waar het koud is.", "[impressed]"),
    "Iapetus_More": ("The dust comes from another moon, Phoebe. It still falls here.", "Het stof komt van een andere maan, Phoebe. Het valt nog steeds.", "[mysterious]"),
    "Harp_Invitation": ("Shall we fly over the north pole? You'll see all the rings!", "Vliegen we over de noordpool? Dan zie je alle ringen!", "[daring, excited]"),
    "Harp_Welcome": ("The rings look like a harp! Move your hand over them.", "De ringen lijken wel een harp! Strijk er eens overheen.", "[whispering, amazed]"),
    "Harp_Fact": ("Close to Saturn the ice goes faster. So there it sounds higher!", "Dicht bij Saturnus gaat het ijs sneller. Dus klinkt het hoger!", "[clever, happy]"),
    "Harp_More": ("The dark ring is almost empty. That's because of the moon Mimas!", "De donkere ring is bijna leeg. Dat komt door de maan Mimas!", "[mysterious]"),
    "Explorer": ("You found every secret of Saturn! You are an explorer!", "Je hebt elk geheim van Saturnus gevonden! Wat een ontdekker!", "[cheering]"),
}
PLACES = {"The waves": "De golven", "Enceladus": "Enceladus", "Titan": "Titan", "Iapetus": "Japetus", "The harp": "De harp"}

# The lesson "Learn more". Each in English and Dutch. The empty line in a text is one in the game too, and a new word goes between <b> and </b>
PHOTO = ("Cassini was here", "Cassini was hier")
LESSON = [
    dict(picture="Saturn_Cassini", title=("The planet with rings", "De planeet met ringen"),
         text=("Saturn is a ball of gas, nine times as wide as the Earth. It is so light that it would float, if you could find a bath that is big enough!\n\nThe spacecraft <b>Cassini</b> flew around it for thirteen years. In 2017 it was almost out of fuel. Then it dived into Saturn, on purpose. So it can never fall on a moon where something may live.",
               "Saturnus is een bol van gas, negen keer zo breed als de aarde. Hij is zo licht dat hij zou drijven, als je een bad kon vinden dat groot genoeg is!\n\nDe ruimtesonde <b>Cassini</b> vloog er dertien jaar omheen. In 2017 was de brandstof bijna op. Toen dook hij expres Saturnus in. Zo kan hij nooit op een maan vallen waar misschien iets leeft."),
         caption=("Cassini in our game, between Saturn and its rings.", "Cassini in ons spel, tussen Saturnus en zijn ringen."), says=("[warm, proud]", "[warm, proud]")),
    dict(picture="Saturn_Thin", title=("Thinner than paper", "Dunner dan papier"),
         text=("The rings are not one disc. They are billions of lumps of ice. Some are like grains of sand, others are as large as a house. And every lump goes around Saturn by itself, in its own <b>orbit</b>.\n\nThe rings are very wide, but in most places only about 10 metres thick. Make them as thin as paper, and they are still almost 3 kilometres wide!",
               "De ringen zijn niet één schijf. Het zijn miljarden brokken ijs. Sommige zijn zo klein als een zandkorrel, andere zo groot als een huis. En elk brok draait in zijn eigen <b>baan</b> om Saturnus.\n\nDe ringen zijn heel breed, maar op de meeste plekken maar zo'n 10 meter dik. Maak je ze zo dun als papier, dan zijn ze nog steeds bijna 3 kilometer breed!"),
         caption=("A piece of the ring from the side. A house of three floors would just fit in.", "Een stukje ring van opzij. Een huis met drie verdiepingen past er net in."), says=("[amazed]", "[amazed]")),
    dict(picture="Saturn_Rounds", title=("Moons that draw", "Manen die tekenen"),
         text=("The moon Daphnis is only 8 kilometres wide. It flies through a narrow gap in the rings, and its gravity pulls at the ice. That makes the waves that you saw.\n\nMimas does it from far away. At the edge of the dark ring, the ice goes around twice while Mimas goes around once. So it always gets a pull at the same spot. That is called <b>resonance</b>.",
               "De maan Daphnis is maar 8 kilometer breed. Hij vliegt door een smalle spleet in de ringen, en zijn zwaartekracht trekt aan het ijs. Zo ontstaan de golven die je zag.\n\nMimas doet het van ver weg. Aan de rand van de donkere ring gaat het ijs twee keer rond terwijl Mimas één keer rondgaat. Zo krijgt het steeds op dezelfde plek een rukje. Dat heet <b>resonantie</b>."),
         caption=("After two rounds, the ice meets Mimas at the same spot again.", "Na twee rondjes komt het ijs Mimas op dezelfde plek weer tegen."), says=("[lively, curious]", "[lively, curious]")),
    dict(picture="Saturn_Snow", title=("The moon that snows", "De maan die sneeuwt"),
         text=("Enceladus is white because it always snows there. Water shoots out of four long cracks and freezes. A part falls back as snow. What goes too fast never comes back, and becomes <b>ring E</b>.\n\nCassini flew right through the fountains, and tasted the ice. It was salty! So there is a sea under the snow. It even has building blocks for life. Could anything live there? Nobody knows yet.",
               "Enceladus is wit omdat het er altijd sneeuwt. Uit vier lange scheuren spuit water, en dat bevriest. Een deel valt terug als sneeuw. Wat te hard gaat, komt nooit meer terug en wordt <b>ring E</b>.\n\nCassini vloog dwars door de fonteinen en proefde het ijs. Het was zout! Er zit dus een zee onder de sneeuw, met bouwstenen voor leven erin. Zou er iets wonen? Dat weet nog niemand."),
         caption=("Enceladus, cut open. The cracks are too wide here, and Cassini is far too large.", "Enceladus, opengesneden. De scheuren zijn te breed, en Cassini is veel te groot."), says=("[softly, mysterious]", "[softly, mysterious]")),
    dict(picture="Saturn_Rain", title=("Rain on Titan", "Regen op Titan"),
         text=("Titan is the only moon with a thick blanket of air. It rains there, and there are rivers and lakes. But at 179 degrees below zero, water is as hard as stone. The rain is liquid <b>methane</b>.\n\nChristiaan Huygens from The Hague discovered Titan in 1655. The lander with his name touched down there 350 years later. And in 2034 a drone will come to fly there: Dragonfly.",
               "Titan is de enige maan met een dikke laag lucht. Het regent er, en er zijn rivieren en meren. Maar bij 179 graden onder nul is water zo hard als steen. De regen is vloeibaar <b>methaan</b>.\n\nChristiaan Huygens uit Den Haag ontdekte Titan in 1655. De lander met zijn naam kwam er 350 jaar later neer. En in 2034 komt er een drone rondvliegen: Dragonfly."),
         caption=("Huygens came in 2005. Dragonfly, on the left, is still being built.", "Huygens kwam in 2005. Aan Dragonfly, links, wordt nog gebouwd."), says=("[amazed, proud]", "[amazed, proud]")),
    dict(picture="Saturn_Snowball", title=("What we changed", "Wat wij veranderden"),
         text=("Throw a snowball straight up on Enceladus, and it gets as high as the Eiffel Tower. After more than two minutes it is back! Ours is much faster.\n\nYou can't surf on the rings either: the lumps float loose, so you would fall right through. A black spot takes many millions of years. And the harp? In space you hear <b>nothing</b>. We made notes out of the speed of the ice.",
               "Gooi je op Enceladus een sneeuwbal recht omhoog, dan komt hij zo hoog als de Eiffeltoren. Pas na ruim twee minuten is hij terug! Die van ons is veel sneller.\n\nSurfen op de ringen kan ook niet: de brokken zweven los, dus je valt er zo doorheen. Een zwarte vlek duurt vele miljoenen jaren. En de harp? In de ruimte hoor je <b>niets</b>. Wij maakten tonen van de snelheid van het ijs."),
         caption=("Both balls to the same scale. Whoever throws is drawn much too large.", "Beide ballen op dezelfde schaal. De gooiers zijn veel te groot getekend."), says=("[honest, amused]", "[honest, amused]")),
    dict(picture="Saturn_Home", title=("Try it at home", "Probeer het thuis"),
         text=("Lay a piece of black paper and a piece of white paper on ice, in the sun or under a lamp. Where does the ice melt first? Now you know how Iapetus got its black half!\n\nAnd look for Saturn at night: a yellowish dot that doesn't twinkle. With a <b>telescope</b> you can see its rings. Galileo thought they were two moons. Christiaan Huygens was the first to understand.",
               "Leg een stukje zwart en een stukje wit papier op ijs, in de zon of onder een lamp. Waar smelt het ijs het eerst? Nu weet je hoe Japetus aan zijn zwarte helft komt!\n\nEn zoek Saturnus aan de avondhemel: een gelige stip die niet twinkelt. Met een <b>telescoop</b> zie je zijn ringen. Galilei dacht dat het twee manen waren. Christiaan Huygens begreep het als eerste."),
         caption=("Black and white paper on ice, and Saturn in a telescope.", "Zwart en wit papier op ijs, en Saturnus in een telescoop."), says=("[playful, curious]", "[playful, curious]")),
]

if __name__ == "__main__":
    wrong = 0
    for name, (english, dutch, _) in SAID.items():
        for text in (english, dutch):
            if len(text) > 70 or len(text.split()) > 12:
                wrong += 1
                print("TOO LONG", name, len(text), "letters", len(text.split()), "words:", text)
    for slide in LESSON:
        for language, (title, text, caption) in enumerate(zip(slide["title"], slide["text"], slide["caption"])):
            words, most = len(text.replace("\n\n", " ").split()), (23, 22)[language]
            print(f"{slide['picture']:16} {('EN', 'NL')[language]} title {len(title)}, {words} words, {len(text)} letters, caption {len(caption)}")
            if len(title) > most or words > 72 or len(caption) > 85:
                wrong += 1
                print("TOO LONG", title)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write("".join(f"{name}\t{english}\t{dutch}\n" for name, (english, dutch, _) in SAID.items()))
    print(len(SAID), "lines,", wrong, "too long")
