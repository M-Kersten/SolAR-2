"""All new words of Neptune, in English and Dutch. The build script in Unity reads the same English lines from words.tsv."""
SAID = {  # Name of the line: English, Dutch, how Wubbo says it
    # The way to Voyager 2, that everybody sees
    "Thunder": ("Well... maybe a little bit.", "Nou ja... een klein beetje dan.", "[small, shaky voice, funny]"),
    "InClouds": ("Stay close to me! I mean... I'll stay close to you.", "Blijf dicht bij me! Ik bedoel... ik blijf dicht bij jou.", "[nervous, then sweet]"),
    "Dare": ("The last planet has five scary places. Do you dare?", "De laatste planeet heeft vijf enge plekken. Durf je?", "[hushed, daring, playful]"),
    # The gale
    "Gale_Invitation": ("That's the fastest wind of all. Do you dare to go in?", "Daar waait de hardste wind van allemaal. Durf je erin?", "[daring, excited]"),
    "Gale_Welcome": ("I'll just measure the wind. Nothing can go wrong!", "Ik meet even de wind. Er kan niets misgaan!", "[cheerful, overconfident]"),
    "Gale_Blown": ("Aaaaah! Pull me in!", "Aaaaah! Trek me binnen!", "[screaming, comical]"),
    "Gale_Pull": ("Grab the rope! Pull, hand over hand!", "Pak het touw! Trek, hand over hand!", "[shouting from far away]"),
    "Gale_Gust": ("Hold on! Another gust!", "Hou vast! Nog een windvlaag!", "[shouting, frightened]"),
    "Gale_Close": ("Almost there! Don't let go!", "Bijna! Niet loslaten!", "[shouting, hopeful]"),
    "Gale_Safe": ("Phew! 2,100 kilometres an hour. I measured it myself!", "Pfoe! 2100 kilometer per uur. Zelf gemeten!", "[out of breath, relieved, then proud]"),
    "Gale_Fact": ("That's more than twice as fast as an airplane!", "Dat is ruim twee keer zo snel als een vliegtuig!", "[impressed]"),
    "Gale_More": ("The Sun is weak here. Why so much wind? Nobody knows!", "De zon is hier zwak. Waarom dan zoveel wind? Niemand weet het!", "[wondering]"),
    # The giant
    "Giant_Invitation": ("Deep in those clouds it flashes. Do you dare to look?", "Diep in die wolken flitst het. Durf je te kijken?", "[mysterious, hushed]"),
    "Giant_Welcome": ("Lightning! Count with me until the thunder comes.", "Bliksem! Tel mee tot je de donder hoort.", "[hushed, tense]"),
    "Giant_Count": ("One... two... three...", "Eén... twee... drie...", "[whispering, slow, tense]"),
    "Giant_Again": ("Three counts. Once more!", "Drie tellen. Nog een keer!", "[nervous, excited]"),
    "Giant_One": ("One...", "Eén...", "[whispering, tense]"),
    "Giant_Who": ("There's somebody standing there! In the clouds!", "Daar staat iemand! In de wolken!", "[amazed, curious]"),
    "Giant_Bigger": ("It's coming closer! It's wearing a helmet!", "Hij komt dichterbij! Hij heeft een helm op!", "[surprised, curious, lively]"),
    "Giant_Wave": ("Maybe it's friendly. Do you dare to wave?", "Misschien is hij aardig. Durf je te zwaaien?", "[small, nervous voice]"),
    "Giant_You": ("It waves back! Wait... that's YOUR shadow!", "Hij zwaait terug! Wacht... dat is JOUW schaduw!", "[amazed, then laughing with relief]"),
    "Giant_Us": ("I wave, and it waves back! It's only our shadow!", "Ik zwaai, en hij zwaait terug! Het is gewoon onze schaduw!", "[amazed, then laughing with relief]"),
    "Giant_Play": ("I'll hold the lamp. Make a funny shadow!", "Ik hou de lamp vast. Maak een gekke schaduw!", "[playful, giggling]"),
    "Giant_Me": ("Did YOU wave just now? Oh... that was me.", "Zwaaide JIJ daar net? O... dat was ik.", "[suspicious whisper, then embarrassed]"),
    "Giant_Fact": ("Voyager 2 heard lightning here. But nobody has ever seen it!", "Voyager 2 hoorde hier bliksem. Maar niemand heeft het ooit gezien!", "[mysterious]"),
    "Giant_More": ("On a misty mountain on Earth you can meet your giant too!", "Op een berg in de mist kun je jouw reus ook tegenkomen!", "[warm, amused]"),
    # Triton
    "Triton_Invitation": ("Triton goes around the wrong way! Do you dare to land?", "Triton draait de verkeerde kant op! Durf je te landen?", "[curious, daring]"),
    "Triton_Welcome": ("Minus 235 degrees! Put your warm hand on that ice.", "Min 235 graden! Leg je warme hand eens op dat ijs.", "[shivering, curious]"),
    "Triton_Crack": ("Uh-oh. Did you hear that?", "O jee. Hoorde je dat?", "[whispering, worried]"),
    "Triton_Under": ("Something is moving. Right under us!", "Er beweegt iets. Vlak onder ons!", "[frightened whisper]"),
    "Triton_Blow": ("Wow! Eight kilometres high!", "Wauw! Acht kilometer hoog!", "[shouting with joy]"),
    "Triton_Black": ("Black snow! And I was just clean.", "Zwarte sneeuw! En ik was net schoon.", "[surprised, then dry]"),
    "Triton_Fact": ("A few degrees warmer, and the ice turns to gas. Boom!", "Een paar graden warmer, en het ijs wordt gas. Boem!", "[impressed]"),
    "Triton_More": ("Voyager 2 saw at least four of these. Nobody ever landed!", "Voyager 2 zag er minstens vier. Niemand is hier ooit geland!", "[wondering]"),
    # The last day of Triton
    "LastDay_Invitation": ("One day this moon will break. Do you dare to watch?", "Ooit breekt deze maan in stukken. Durf je te kijken?", "[hushed, serious]"),
    "LastDay_Welcome": ("Triton creeps closer to Neptune. Grab the planet, and pull!", "Triton kruipt naar Neptunus toe. Pak de planeet, en trek!", "[mysterious, eager]"),
    "LastDay_One": ("That was a billion years! Go on!", "Dat was een miljard jaar! Ga door!", "[amazed, eager]"),
    "LastDay_Groan": ("Do you hear the ground groan? Neptune is pulling at us!", "Hoor je de grond kreunen? Neptunus trekt aan ons!", "[nervous]"),
    "LastDay_Break": ("It's breaking! Hold me tight!", "Hij breekt! Hou me vast!", "[screaming, frightened]"),
    "LastDay_Ring": ("Oh... A whole moon became a ring.", "O... Een hele maan is een ring geworden.", "[in awe, very soft]"),
    "LastDay_Fact": ("This really happens, in over three billion years. We think.", "Dit gebeurt echt, over ruim drie miljard jaar. Denken we.", "[softly, impressed]"),
    "LastDay_More": ("Then Neptune has rings like Saturn. Who will see them?", "Dan heeft Neptunus ringen zoals Saturnus. Wie zal ze zien?", "[dreamy, wondering]"),
    # The dark
    "Dark_Invitation": ("Behind Neptune it's darker than anywhere. Do you dare?", "Achter Neptunus is het donkerder dan waar ook. Durf je?", "[hushed, serious]"),
    "Dark_Welcome": ("There goes the Sun. Now we only have our lamps.", "Daar gaat de zon. Nu hebben we alleen onze lampen nog.", "[softly, a little scared]"),
    "Dark_Ask": ("Will you put out this lantern? I'll stay right beside you.", "Doe jij deze lantaarn uit? Ik blijf vlak naast je.", "[softly, brave, warm]"),
    "Dark_Out": ("Shhh. Just wait. Your eyes need time.", "Sst. Wacht maar. Je ogen moeten even wennen.", "[whispering]"),
    "Dark_Ring": ("There! A ring! You can only see it in the dark.", "Daar! Een ring! Die zie je alleen in het donker.", "[whispering, amazed]"),
    "Dark_Find": ("The bright pieces have names. One is called Courage. Find it!", "De lichte stukjes hebben namen. Eén heet Moed. Zoek het maar!", "[whispering, eager]"),
    "Dark_Brother": ("That piece is called Brotherhood.", "Dat stukje heet Broederschap.", "[softly, warm]"),
    "Dark_Equal": ("That one is called Equality.", "En dat heet Gelijkheid.", "[softly, warm]"),
    "Dark_Free": ("This was Freedom. You can hardly see it any more.", "Dit was Vrijheid. Die zie je haast niet meer.", "[softly, a bit sad]"),
    "Dark_Gone": ("Courage should be here. It's gone! Nobody knows exactly why.", "Hier hoort Moed te zijn. Die is weg! Niemand weet precies waarom.", "[puzzled, softly]"),
    "Dark_Yours": ("I think you have it now.", "Volgens mij heb jij hem nu.", "[very warm, tender, softly]"),
    "Dark_Fact": ("I was scared, and I went anyway. That's courage!", "Ik was bang, en ik ging toch. Dat is moed!", "[proud, moved]"),
    "Dark_More": ("That ring is real. Look it up at home: Courage!", "Die ring bestaat echt. Zoek thuis maar op: Courage!", "[warm, eager]"),
    "Explorer": ("You dared everything! Now nothing scares me any more. Almost nothing.", "Jij durfde alles! Nu ben ik nergens meer bang voor. Bijna nergens.", "[cheering, then sheepish]"),
}
PLACES = {"The gale": "De orkaan", "The giant": "De reus", "Triton": "Triton", "Triton's last day": "Tritons laatste dag", "The dark": "Het donker"}

# The lesson "Learn more". Each in English and Dutch. The empty line in a text is one in the game too, and a new word goes between <b> and </b>
PHOTO = ("The last planet", "De laatste planeet")
# On the page of Neptune in the passport
LEARNED = ("The wind is faster\nthan sound\non Earth.", "De wind is sneller\ndan het geluid\nop aarde.")
LESSON = [
    dict(picture="Neptune_Sums", title=("Found with a pen", "Gevonden met een pen"),
         text=("Uranus did not move the way it should. Something far away was pulling at it! In France, Urbain Le Verrier worked out where that had to be. So did John Couch Adams in England.\n\nIn 1846 Johann Galle pointed his telescope at that spot. He found a new <b>planet</b> that same night! Since then, Neptune has only gone round the Sun once. That took 165 years.",
               "Uranus bewoog niet zoals het hoorde. Iets in de verte trok eraan! In Frankrijk rekende Urbain Le Verrier uit waar dat moest zijn. John Couch Adams deed dat in Engeland ook.\n\nIn 1846 richtte Johann Galle zijn telescoop op die plek. Dezelfde nacht nog vond hij een nieuwe <b>planeet</b>! Sindsdien is Neptunus pas één keer rond de zon geweest. Dat duurde 165 jaar."),
         caption=("The sums pointed here. Neptune was less than one degree away.", "De som wees hierheen. Neptunus stond er nog geen graad naast."), says=("[lively, curious]", "[lively, curious]")),
    dict(picture="Neptune_Wind", title=("The fastest wind", "De hardste wind"),
         text=("On Neptune the wind can blow at more than 2,000 kilometres an hour. That is four times as fast as in the worst tornado on Earth!\n\nWhere does that wind come from? The Sun is so far away that it gives 900 times less light than on Earth. But Neptune is still <b>warm inside</b>. It gives off more than twice as much heat as it gets. Maybe that drives the wind.",
               "Op Neptunus kan het harder waaien dan 2000 kilometer per uur. Dat is vier keer zo snel als in de zwaarste tornado op aarde!\n\nWaar komt die wind vandaan? De zon staat zo ver weg dat ze 900 keer minder licht geeft dan bij ons. Maar Neptunus is <b>vanbinnen warm</b>. Hij geeft ruim twee keer zoveel warmte af als hij krijgt. Misschien jaagt dat de wind aan."),
         caption=("The fastest winds, in kilometres an hour.", "De hardste winden, in kilometer per uur."), says=("[amazed, lively]", "[amazed, lively]")),
    dict(picture="Neptune_Storm", title=("A storm that vanished", "Een storm die verdween"),
         text=("In 1989 <b>Voyager 2</b> photographed a dark storm as big as the Earth. The red storm on Jupiter has been raging for more than 150 years. How old would this one get?\n\nFive years later the Hubble telescope looked again. The storm was gone! Since then, new dark storms have come and gone. Most of them only last a few years. Nobody knows exactly why they vanish.",
               "In 1989 fotografeerde <b>Voyager 2</b> een donkere storm, zo groot als de aarde. De rode storm op Jupiter raast al meer dan 150 jaar. Hoe oud zou deze worden?\n\nVijf jaar later keek de Hubble-telescoop nog eens. De storm was weg! Sindsdien kwamen en gingen er nieuwe donkere stormen. De meeste duren maar een paar jaar. Niemand weet precies waarom ze verdwijnen."),
         caption=("1989: a dark storm, as wide as the Earth. 1994: nothing left.", "1989: een donkere storm, zo breed als de aarde. 1994: niets meer."), says=("[mysterious, surprised]", "[mysterious, surprised]")),
    dict(picture="Neptune_Triton", title=("A captured moon", "Een gevangen maan"),
         text=("Neptune's big moon <b>Triton</b> goes round the wrong way. No other big moon does that! So we think that Triton once flew round the Sun by itself, like Pluto, until Neptune caught it.\n\nIt is minus 235 degrees there, and still something happens. Voyager 2 saw dark fountains of gas and dust, eight kilometres high. In more than three billion years, Triton comes too close and breaks.",
               "De grote maan <b>Triton</b> draait de verkeerde kant op om Neptunus. Geen andere grote maan doet dat! We denken dat Triton ooit zelf om de zon vloog, net als Pluto, tot Neptunus hem ving.\n\nHet is er min 235 graden, en toch gebeurt er iets. Voyager 2 zag donkere fonteinen van gas en stof, acht kilometer hoog. Over ruim drie miljard jaar komt Triton te dichtbij en breekt hij."),
         caption=("Other big moons go along with their planet. Triton goes against it.", "Andere grote manen draaien met hun planeet mee. Triton gaat ertegenin."), says=("[amazed, lively]", "[amazed, lively]")),
    dict(picture="Neptune_Last", title=("The last look", "De laatste blik"),
         text=("In August 1989 Voyager 2 flew just above the clouds of Neptune, twelve years after it left home. It was the last planet on its way. Nobody has been back since.\n\nAfter that its cameras were switched off, to save power. But it is still flying, far beyond all the planets. Its messages take about twenty hours to reach us. A few of its instruments are still <b>listening</b>.",
               "In augustus 1989 scheerde Voyager 2 over de wolken van Neptunus, twaalf jaar na zijn vertrek. Het was de laatste planeet op zijn weg. Sindsdien is er niemand meer geweest.\n\nDaarna gingen zijn camera's uit, om stroom te sparen. Maar hij vliegt nog steeds, ver voorbij alle planeten. Zijn berichten zijn zo'n twintig uur onderweg. Een paar van zijn instrumenten <b>luisteren</b> nog."),
         caption=("Voyager 2 in our game. After this planet there were only stars.", "Voyager 2 in ons spel. Na deze planeet kwamen er alleen nog sterren."), says=("[softly, warm, a bit sad]", "[softly, warm, a bit sad]")),
    dict(picture="Neptune_Blue", title=("What we changed", "Wat wij veranderden"),
         text=("Our Neptune is bright blue. That is how the old photos looked, but they had been made too blue. Really it is pale, almost like Uranus!\n\nLightning? Voyager 2 heard it with its radio, but nobody has ever seen it. And our giant was much too big. But on a misty mountain on Earth you can really meet one. It is called a <b>Brocken spectre</b>.",
               "Onze Neptunus is felblauw. Zo zagen oude foto's eruit, maar die waren te blauw gemaakt. In het echt is hij bleek, bijna net als Uranus!\n\nBliksem? Voyager 2 hoorde die met zijn radio, maar niemand heeft hem ooit gezien. En onze reus was veel te groot. Maar op een berg in de mist kun je er echt een tegenkomen. Zo'n reus heet een <b>Brockenspook</b>."),
         caption=("Left: Neptune as we paint it. Right: what it really looks like.", "Links: Neptunus zoals wij hem verven. Rechts: hoe hij echt is."), says=("[honest, amused]", "[honest, amused]")),
    dict(picture="Neptune_Home", title=("Try it at home", "Probeer het thuis"),
         text=("Is there a thunderstorm? Stay inside, and count after every flash. Three counts is one kilometre. Is the storm coming closer, or going away?\n\nMake your own <b>giant</b>. Stand in a dark room between a torch and the wall, and walk towards the torch. What happens to your shadow? Now you know how ours got so big!",
               "Onweert het? Blijf binnen, en tel na elke flits. Drie tellen is één kilometer. Komt het onweer dichterbij, of trekt het weg?\n\nMaak je eigen <b>reus</b>. Ga in een donkere kamer tussen een zaklamp en de muur staan, en loop naar de zaklamp toe. Wat gebeurt er met je schaduw? Nu weet je hoe die van ons zo groot werd!"),
         caption=("The closer you are to the lamp, the bigger your giant.", "Hoe dichter je bij de lamp staat, hoe groter je reus."), says=("[playful, curious]", "[playful, curious]")),
]

if __name__ == "__main__":
    import sys
    wrong = 0
    for name, (english, dutch, _) in SAID.items():
        for text in (english, dutch):
            if len(text) > 71 or len(text.split()) > 12:
                wrong += 1; print("TOO LONG", name, len(text), "letters", len(text.split()), "words:", text)
    for slide in LESSON:
        for language, (title, text, caption) in enumerate(zip(slide["title"], slide["text"], slide["caption"])):
            words, most = len(text.replace("\n\n", " ").split()), (23, 22)[language]
            if len(title) > most or words > 72 or len(caption) > 85:
                wrong += 1; print("TOO LONG", ("EN", "NL")[language], title, len(title), words, "words, caption", len(caption))
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write("".join(f"{name}\t{english}\t{dutch}\n" for name, (english, dutch, _) in SAID.items()))
    print(len(SAID), "lines,", wrong, "too long; letters", sum(len(a) for a, b, c in SAID.values()), sum(len(b) for a, b, c in SAID.values()), "lesson", sum(len(s["text"][0]) for s in LESSON), sum(len(s["text"][1]) for s in LESSON))
