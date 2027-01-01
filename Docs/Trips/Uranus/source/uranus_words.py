"""All new words of Uranus, in English and Dutch. The build script in Unity has the same English lines; check.py compares them."""
SAID = {  # Name of the line: English, Dutch, how Wubbo says it
    "LongDay_Invitation": ("Want to see a day that takes 84 years?", "Wil je een dag zien die 84 jaar duurt?", "[playful, mysterious]"),
    "LongDay_Welcome": ("This is the North Pole. The Sun came up in 2007!", "Dit is de noordpool. De zon kwam hier op in 2007!", "[amazed]"),
    "LongDay_Turn": ("That wheel is one year here: 84 of ours. Turn it back!", "Dat stuurwiel is één jaar hier: 84 bij ons. Draai het terug!", "[excited, eager]"),
    "LongDay_Blink": ("Did you see that? Voyager! The only visitor, and gone again.", "Zag je dat? Voyager! De enige bezoeker, en alweer weg.", "[surprised]"),
    "LongDay_Yesterday": ("1957! There's Sputnik. Here that's only yesterday afternoon.", "1957! Daar is Spoetnik. Hier was dat pas gistermiddag.", "[amazed, happy]"),
    "LongDay_Future": ("This hasn't happened yet! Who comes before it gets dark?", "Dit moet nog gebeuren! Wie komt er voor het donker wordt?", "[curious, hopeful]"),
    "LongDay_Birthday": ("Happy birthday, Sputnik! Exactly one year old!", "Hoera voor Spoetnik! Precies één jaar oud!", "[cheering]"),
    "LongDay_Sunset": ("In 2050 the Sun goes down. How old will you be then?", "In 2050 gaat de zon onder. Hoe oud ben jij dan?", "[softly, curious]"),
    "LongDay_Fact": ("Everybody we met on our trip flew within this one year!", "Iedereen die we ontmoetten, vloog in dit ene jaar!", "[impressed]"),
    "LongDay_More": ("Count in Uranus years, and you're still zero. Me too!", "In jaren van Uranus ben jij nog nul. Ik ook!", "[amused]"),
    "Bump_Invitation": ("Why does it lie on its side? Come, back in time!", "Waarom ligt hij op zijn kant? Kom, terug in de tijd!", "[curious, eager]"),
    "Bump_Welcome": ("Four billion years ago, Uranus stood up straight! We think.", "Vier miljard jaar geleden stond Uranus nog rechtop! Denken we.", "[amazed]"),
    "Bump_Aim": ("A world comes flying! Point where it has to hit Uranus.", "Er komt een wereld aanvliegen! Wijs aan waar hij Uranus raakt.", "[excited]"),
    "Bump_Duck": ("Duck!", "Pas op! Bukken!", "[shouting, playful]"),
    "Bump_Standing": ("It's still standing! Now aim high, or low.", "Hij staat nog! Mik nu eens hoog, of laag.", "[amused]"),
    "Bump_Falls": ("Strike! It's falling over!", "Raak! Hij valt om!", "[cheering]"),
    "Bump_Fact": ("It never got up again. Rings and moons went along with it.", "Hij kwam nooit meer overeind. Zijn ringen en manen gingen mee.", "[impressed]"),
    "Bump_More": ("Nobody was there, of course. We think it went like this.", "Er was natuurlijk niemand bij. Maar zo is het gegaan, denken we.", "[amused, softly]"),
    "Diamonds_Invitation": ("It smells of rotten eggs here! Shall we go deeper?", "Het ruikt hier naar rotte eieren! Zullen we dieper gaan?", "[disgusted, amused]"),
    "Diamonds_Welcome": ("Maybe it rains diamonds down here! Hold out your hand.", "Misschien regent het hier diamanten! Hou je hand maar op.", "[hushed, amazed]"),
    "Diamonds_Caught": ("Got one! Now hold it up to the lantern.", "Hebbes! Hou hem nu eens bij de lantaarn.", "[delighted]"),
    "Diamonds_Fact": ("Everything above us squeezes so hard that diamonds form. Maybe!", "Alles boven ons drukt zo hard dat er diamant ontstaat. Misschien!", "[impressed]"),
    "Diamonds_More": ("Nobody could ever look. But with lasers, it worked in a lab!", "Niemand kon ooit kijken. Maar in een lab lukte het, met lasers!", "[proud]"),
    "Miranda_Invitation": ("That moon has a huge cliff! Shall we look over the edge?", "Dat maantje heeft een enorm klif! Zullen we over de rand kijken?", "[curious, daring]"),
    "Miranda_Welcome": ("Twenty kilometres deep! Hands up, and our deck lets go.", "Twintig kilometer diep! Handen omhoog, dan laat ons dek los.", "[amazed, a little scared]"),
    "Miranda_Fall": ("Aaaaah! Oh. Is this all?", "Aaaaah! O. Is dit alles?", "[screaming, then puzzled]"),
    "Miranda_Tea": ("Twelve minutes to go before we're down. Tea?", "Nog twaalf minuten, dan zijn we beneden. Kopje thee?", "[dry, amused]"),
    "Miranda_Fact": ("Miranda is so small that it hardly pulls. We fall like feathers!", "Miranda is zo klein dat ze nauwelijks trekt. We vallen als veertjes!", "[amused]"),
    "Miranda_More": ("Voyager took one good look at it. Nobody ever came back.", "Voyager heeft er één keer goed naar gekeken. Daarna kwam niemand meer.", "[softly, wondering]"),
    "OtherHalf_Invitation": ("There's no good map of this moon's other half. Shall we look?", "Van de andere helft bestaat geen goede kaart. Gaan we kijken?", "[mysterious, eager]"),
    "OtherHalf_Welcome": ("Here our map stops. It was dark when Voyager came by!", "Hier houdt onze kaart op. Het was donker toen Voyager langskwam!", "[amazed]"),
    "OtherHalf_Draw": ("What's here? You decide! Draw mountains with your hand.", "Wat is hier? Jij mag het zeggen! Teken bergen met je hand.", "[playful, inviting]"),
    "OtherHalf_Sun": ("Now the Sun shines here. A good time to come back!", "Nu schijnt hier de zon. Een goed moment om terug te komen!", "[amazed, hopeful]"),
    "OtherHalf_Fact": ("That's what it looks like, until somebody goes to check.", "Zo ziet het eruit, tot er iemand gaat kijken.", "[proud]"),
    "OtherHalf_More": ("Maybe that's you. Then you can see if you were right!", "Misschien ben jij dat wel. Dan weet je of het klopt!", "[warm, hopeful]"),
    "Explorer": ("You've seen more of Uranus than anybody before you. Explorer!", "Jij hebt meer van Uranus gezien dan wie dan ook. Ontdekker!", "[cheering]"),
}
PLACES = {"The long day": "De lange dag", "The big bump": "De grote botsing", "The diamond sea": "De diamantzee", "Miranda": "Miranda", "The other half": "De andere helft"}

# The lesson "Learn more". Each in English and Dutch. The empty line in a text is one in the game too, and a new word goes between <b> and </b>
PHOTO = ("Voyager was here", "Voyager was hier")
LESSON = [
    dict(picture="Uranus_Voyager", title=("One visitor, one day", "Eén bezoeker, één dag"),
         text=("Uranus is four times as wide as the Earth. It is so far away that sunlight needs more than two and a half hours to get there.\n\nIn January 1986 the spacecraft <b>Voyager 2</b> raced past it. It took its best photos in one day! They showed eleven new moons and two new rings. Then it flew on to Neptune. Nobody has ever gone back.",
               "Uranus is vier keer zo breed als de aarde. Hij staat zo ver weg dat zonlicht er ruim tweeënhalf uur over doet.\n\nIn januari 1986 schoot de ruimtesonde <b>Voyager 2</b> erlangs. Hij maakte zijn beste foto's op één dag! Daarop stonden elf nieuwe manen en twee nieuwe ringen. Daarna vloog hij door naar Neptunus. Niemand is ooit teruggegaan."),
         caption=("Voyager 2 in our game, above the clouds of Uranus.", "Voyager 2 in ons spel, boven de wolken van Uranus."), says=("[warm, proud]", "[warm, proud]")),
    dict(picture="Uranus_Blink", title=("Found by accident", "Bij toeval gevonden"),
         text=("William Herschel and his sister Caroline were musicians. At home they made telescopes. In 1781 William looked at the stars from the back garden. One of them turned out to be a planet!\n\nIn 1977 scientists wanted to see Uranus slide in front of a star. But the star blinked before Uranus got there, and again after it. That is how they found the <b>rings</b>.",
               "William Herschel en zijn zus Caroline waren muzikanten. Thuis maakten ze telescopen. In 1781 keek William in de achtertuin naar de sterren. Eén daarvan bleek een planeet te zijn!\n\nIn 1977 wilden onderzoekers zien hoe Uranus voor een ster langs schoof. Maar de ster knipperde al voordat Uranus er was, en daarna weer. Zo vonden ze de <b>ringen</b>."),
         caption=("How bright the star was. Every dip is a ring, and the wide gap is Uranus.", "Hoe helder de ster was. Elke dip is een ring, en het brede gat is Uranus."), says=("[lively, curious]", "[lively, curious]")),
    dict(picture="Uranus_Tilt", title=("The planet on its side", "De omgevallen planeet"),
         text=("Other planets spin like a top. Uranus rolls around the Sun on its side. We think that another world once crashed into it, at least twice as heavy as the Earth.\n\nThat is why its poles have a day of 42 years, and then a night of 42 years! Together that is one <b>year</b> on Uranus: 84 of ours. At the north pole, the Sun came up in 2007.",
               "Andere planeten draaien als een tol. Uranus rolt op zijn kant om de zon. We denken dat er ooit een andere wereld tegenaan botste, minstens twee keer zo zwaar als de aarde.\n\nDaardoor is het op de polen 42 jaar dag, en dan 42 jaar nacht! Samen is dat één <b>jaar</b> op Uranus: 84 van onze jaren. Op de noordpool kwam de zon op in 2007."),
         caption=("The red dot is the north pole. It has one long day and one long night.", "De rode stip is de noordpool. Die heeft één lange dag en één lange nacht."), says=("[amazed]", "[amazed]")),
    dict(picture="Uranus_Half", title=("Half a map", "Een halve kaart"),
         text=("When Voyager 2 came by, one half of every moon was dark. So we only have good maps of the other half. That is where the huge cliff of <b>Miranda</b> is.\n\nYears later Ted Stryk looked at the old photos again, and found a few vague shapes. A bit of light from Uranus had fallen on the dark side. Now the Sun shines there. But nobody is there to take photos!",
               "Toen Voyager 2 langskwam, was de helft van elke maan donker. Dus hebben we alleen van de andere helft goede kaarten. Daar is ook het enorme klif van <b>Miranda</b>.\n\nJaren later bekeek Ted Stryk de oude foto's nog eens, en vond een paar vage vormen. Er was wat licht van Uranus op de donkere kant gevallen. Nu schijnt daar de zon. Maar er is niemand om foto's te maken!"),
         caption=("Miranda: what Voyager 2 saw, and what is still missing.", "Miranda: wat Voyager 2 zag, en wat er nog ontbreekt."), says=("[softly, mysterious]", "[softly, mysterious]")),
    dict(picture="Uranus_Diamonds", title=("Does it rain diamonds?", "Regent het diamanten?"),
         text=("Uranus is called an <b>ice giant</b>. But that ice is a hot, thick soup of water, ammonia and methane. Everything above it presses so hard that diamonds may form there!\n\nNobody can go and look. So scientists shot at a piece of plastic with a strong laser, to press it just as hard. For a moment, there were tiny diamonds in it. And the clouds of Uranus? They smell of rotten eggs.",
               "Uranus heet een <b>ijsreus</b>. Maar dat ijs is een hete, dikke soep van water, ammoniak en methaan. Alles erboven drukt zo hard dat er diamanten in kunnen ontstaan!\n\nNiemand kan er gaan kijken. Dus schoten onderzoekers met een sterke laser op een stukje plastic, om het net zo hard te persen. Heel even zaten er piepkleine diamantjes in. En de wolken van Uranus? Die ruiken naar rotte eieren."),
         caption=("Uranus, cut open. If there are any diamonds, nobody knows for sure.", "Uranus, opengesneden. Of er echt diamanten zijn, weet niemand zeker."), says=("[amazed, lively]", "[amazed, lively]")),
    dict(picture="Uranus_Cliff", title=("What we changed", "Wat wij veranderden"),
         text=("Deep in Uranus it is about as hot as on the outside of the Sun. Our deck would be crushed at once. And the big crash took days, not seconds.\n\nThe fall on Miranda is as slow as the real one. But it takes twelve minutes to get down, and we took you back after half a minute. And the mountains on the other half? We didn't make those up. <b>You did!</b>",
               "Diep in Uranus is het ongeveer zo heet als aan de buitenkant van de zon. Ons dek zou meteen geplet worden. En de grote botsing duurde dagen, geen seconden.\n\nDe val op Miranda is net zo langzaam als in het echt. Maar naar beneden duurt twaalf minuten, en wij haalden je na een halve minuut terug. En de bergen op de andere helft? Die hebben wij niet verzonnen. <b>Dat was jij!</b>"),
         caption=("The cliff next to Mount Everest, to the same scale. It may be a bit lower.", "Het klif naast de Mount Everest, op dezelfde schaal. Misschien is het iets lager."), says=("[honest, amused]", "[honest, amused]")),
    dict(picture="Uranus_Home", title=("Try it at home", "Probeer het thuis"),
         text=("Push a skewer through an orange and draw a dot next to it: the pole. Carry it around a lamp, and keep the skewer pointing at the same wall. When is the dot in the light?\n\nOn a very dark night you can just see Uranus. With <b>binoculars</b> and a star map it is easier. Draw the stars around it, and look again after a month. What has moved?",
               "Prik een satéprikker door een sinaasappel en zet er een stip naast: de pool. Loop daarmee om een lamp, en laat de prikker steeds naar dezelfde muur wijzen. Wanneer is de stip in het licht?\n\nIn een heel donkere nacht kun je Uranus net zien. Met een <b>verrekijker</b> en sterrenkaart lukt het beter. Teken de sterren eromheen, en kijk over een maand weer. Wat is er verschoven?"),
         caption=("An orange on its side, on its way around the lamp.", "Een sinaasappel op zijn kant, op weg om de lamp."), says=("[playful, curious]", "[playful, curious]")),
]

if __name__ == "__main__":
    import sys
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
