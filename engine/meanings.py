"""What a festival means, told as a dive: what you see on top, then what lies under it, layer by layer.

Each entry says only what its sources say. Customs vary by region and family, so the page says so too. An entry's "slugs"
are the festival pages that show it; a festival with no entry simply has no dive on its page.
"""

_W = "https://en.wikipedia.org/wiki/"
_O = "https://ottawahindutemple.com/library/"
_SPEAK = ("sweets", "Sweet words", "In Maharashtra, people share sesame and jaggery sweets and say “tilgul ghya, goad goad bola”: take this sweet, and speak sweetly.")
_NORTH = ("sun", "The sun turns north", "The sun enters Makara, Capricorn, and its northward journey, Uttarayana, begins. Tradition calls it the auspicious half of the year.")
_GIVE = ("hands", "Giving", "It is one of the year’s big days for charity. In the North, families give away khichdi, or the rice and dal to cook it.")

DIVES = [
    {"slugs": ("bhogi",), "home": ("telugu/", "bhogi"), "name": "Bhogi", "why": "Let go of the old, so there is room for the new.", "see": "A bonfire before dawn, and children showered with berries and flowers", "icon": "fire",
     "layers": [
         ("broom", "A clean start", "Old, worn-out things leave the house. The day closes one year of the sun and clears the ground for the next."),
         ("berries", "Bhogi pallu", "Elders pour jujube berries, petals and coins over the little ones to bless them and keep the evil eye away."),
         ("fire", "Letting go", "What goes into the fire stands for more than clutter. Tradition holds that the past year’s troubles go with it.")],
     "do": "No bonfire? Light a diya, and give away one bag of things you no longer use.",
     "ask": "What did your family throw on the Bhogi fire?",
     "src": [("Bhogi, Hindu Temple of Ottawa library", _O + "south-india/bhogi"), ("Bhogi, Wikipedia", _W + "Bhogi")]},
    {"slugs": ("lohri",), "home": ("", "lohri"), "name": "Lohri", "why": "Share warmth as the days grow longer in Punjab, and cheer new babies and new couples.", "see": "A bonfire, folk songs, peanuts and popcorn", "icon": "fire",
     "layers": [
         ("sesame", "Sharing with the fire", "Sesame, peanuts and popcorn go into the flames as well as round the circle."),
         ("hands", "A folk hero", "The songs remember Dulla Bhatti, honoured in Punjab for rescuing girls who were being taken away to be sold."),
         ("home", "New beginnings", "A home with a new baby or a new marriage celebrates the loudest."),
         ("sun", "Longer days", "Under it all is the turn of the season: in Punjab the darkest days are over, and the harvest is on its way.")],
     "do": "Put peanuts, popcorn and sesame sweets on the table, light a diya and learn one Lohri song together.",
     "ask": "Who taught you the Lohri songs?",
     "src": [("Lohri, Wikipedia", _W + "Lohri")]},
    {"slugs": ("makara-sankranti", "makar-sankranti"), "home": ("", "makar-sankranti"), "name": "Makar Sankranti", "why": "Thank the sun for the harvest, speak sweetly and give.", "see": "Kites, rangoli and sesame sweets", "icon": "kite",
     "layers": [("grain", "Thanks for the harvest", "In India it is a midwinter harvest festival, and people worship Surya, the sun, who made the crop grow."), _SPEAK, _GIVE, _NORTH],
     "do": "Share sesame sweets with a neighbour, and give a bag of rice and dal to your local food bank.",
     "ask": "Is there someone you’d like to make up with this Sankranti?",
     "src": [("Makar Sankranti, Wikipedia", _W + "Makar_Sankranti"), ("Makar Sankranti, Hindu Temple of Ottawa library", _O + "festival/makar-sankranti")]},
    {"slugs": ("thai-pongal",), "home": ("tamil/", "thai-pongal"), "name": "Thai Pongal", "why": "Say thank you for food: to the sun, the animals and the farmers.", "see": "A pot of sweet rice boiling over, and a kolam at the door", "icon": "pot",
     "layers": [
         ("pot", "Overflowing", "Pongal means “boiling over”. When the milk and rice spill, everyone shouts “Pongalo Pongal!”"),
         ("grain", "Thank you, farmers", "The heart of the day is thanks: to the sun, to nature, and to the animals and people who grow our food."),
         ("home", "Coming together", "Families visit the temple, meet friends and exchange gifts, and old bonds are made new."),
         _NORTH],
     "do": "Cook pongal on the stove and let it boil over a little, with a tray underneath. Shout when it does.",
     "ask": "Who grew the food on your plate today?",
     "src": [("Pongal, Wikipedia", _W + "Pongal_(festival)"), ("Makar Sankranti, Hindu Temple of Ottawa library", _O + "festival/makar-sankranti")]},
    {"slugs": ("uttarayan",), "home": ("gujarati/", "uttarayan"), "name": "Uttarayan", "why": "Greet the sun as it turns north, with everyone on the roof.", "see": "A sky full of kites", "icon": "kite",
     "layers": [
         ("kite", "Everyone on the roof", "In Gujarat the day is spent on rooftops, flying paper and bamboo kites and trying to cut each other’s strings."),
         ("hands", "Giving", "Behind the fun is one of the year’s big days for charity."),
         ("arrow", "Bhishma’s wait", "In the Mahabharata, Bhishma lies on a bed of arrows and waits for the sun to turn north before he gives up his life."),
         _NORTH],
     "do": "Fly a kite if the weather allows. If it doesn’t, make paper ones and hang them in a window.",
     "ask": "Whose roof did you fly kites from?",
     "src": [("Makar Sankranti, Wikipedia", _W + "Makar_Sankranti"), ("Makar Sankranti, Hindu Temple of Ottawa library", _O + "festival/makar-sankranti")]},
    {"slugs": ("kanuma",), "home": ("telugu/", "kanuma"), "name": "Kanuma", "why": "Thank the animals that worked beside us all year.", "see": "Cattle with painted horns, garlands and bells", "icon": "cow",
     "layers": [
         ("cow", "A day off for the animals", "They are bathed, dressed up and fed festive food, often the same dishes the family eats."),
         ("grain", "A thank-you", "They pulled the plough all year. This is the day the farmer turns to thank them."),
         ("hill", "Krishna and the hill", "The day is linked with Krishna, who lifted Govardhana hill to shelter the cowherds and their cattle from Indra’s rains.")],
     "do": "Put out food for the birds, or give to an animal shelter.",
     "ask": "Did your family keep cows? What were their names?",
     "src": [("Kanuma, Hindu Temple of Ottawa library", _O + "south-india/kanuma")]},
    {"slugs": ("mattu-pongal",), "home": ("tamil/", "mattu-pongal"), "name": "Mattu Pongal", "why": "Honour the cattle, and pray for brothers and sisters.", "see": "Cattle with painted horns and garlands", "icon": "cow",
     "layers": [
         ("cow", "Dressed for the day", "Cattle are washed, their horns are painted, and turmeric and kumkum go on their foreheads."),
         ("grain", "A prayer for the herd", "Families ask for the cattle to thrive, with the blessings of Indra and of Krishna, the cowherd."),
         ("hands", "Sisters and brothers", "Some sisters set out a little festival rice for the birds, with a prayer for their brothers’ well-being.")],
     "do": "Leave a little food out for the birds, and call your brother or sister.",
     "ask": "Did your family keep cows? What were their names?",
     "src": [("Mattu Pongal, Wikipedia", _W + "Mattu_Pongal")]},
    {"slugs": ("thai-poosam",), "home": ("tamil/", "thai-poosam"), "name": "Thaipusam", "why": "Carry a burden with love, and remember Murugan’s victory.", "see": "Devotees carrying kavadis and pots of milk to Murugan’s temple", "icon": "vel",
     "layers": [
         ("pot", "Weeks of getting ready", "Before the walk come vegetarian food, fasting and self-restraint."),
         ("hands", "A burden, by choice", "The kavadi is a load you carry on purpose, a way of paying a spiritual debt."),
         ("vel", "A mother’s gift", "The day marks Murugan’s victory over Surapadman, won with the vel, the spear his mother Parvati gave him.")],
     "do": "Walk to the temple if you can, or offer a small pot of milk at home.",
     "ask": "What would you give up for a few weeks, and what for?",
     "src": [("Thaipusam, Wikipedia", _W + "Thaipusam")]},
    {"slugs": ("vasant-panchami",), "home": ("", "vasant-panchami"), "name": "Vasant Panchami", "why": "Welcome spring, and ask Saraswati for the gift of learning.", "see": "Yellow clothes, yellow flowers and sweet dishes", "icon": "flower",
     "layers": [
         ("flower", "The colour of the fields", "Yellow is for the mustard in flower. Spring is coming."),
         ("book", "First letters", "Many families help a small child write their first words on this day."),
         ("veena", "Saraswati", "It is the day of the goddess of knowledge, language, music and all the arts.")],
     "do": "Wear yellow, and write a first letter with a little one in a plate of rice.",
     "ask": "What do you want to learn this year?",
     "src": [("Vasant Panchami, Wikipedia", _W + "Vasant_Panchami")]},
    {"slugs": ("maha-shivaratri",), "home": ("", "maha-shivaratri"), "name": "Maha Shivaratri", "why": "Stay awake with Shiva, and let light overcome darkness.", "see": "A fast, and a temple that stays open all night", "icon": "moon",
     "layers": [
         ("leaf", "Milk and bilva", "Milk is poured over the linga, and bilva leaves are the offering you’ll see most."),
         ("poison", "The stories", "Some say this is the night Shiva married Parvati, some the night of his dance. Others remember how he held the world’s poison in his throat."),
         ("hands", "A quiet promise", "People sit with honesty, forgiveness, charity and doing no harm."),
         ("lamp", "Light in the dark", "Staying awake is the point: the night stands for overcoming darkness and ignorance, in yourself and in the world.")],
     "do": "Stay up an hour later than usual with one lamp and no phone.",
     "ask": "Which Shiva story did you hear first?",
     "src": [("Maha Shivaratri, Wikipedia", _W + "Maha_Shivaratri")]},
    {"slugs": ("holi",), "home": ("", "holi"), "name": "Holi", "why": "Good wins over evil, and quarrels end in colour.", "see": "Colour on every face", "icon": "colour",
     "layers": [
         ("flower", "Spring", "In India winter is over, and everyone is outside again."),
         ("colour", "Radha and Krishna", "The colours recall Krishna playfully colouring Radha’s face."),
         ("fire", "The fire the night before", "Holika tricked her nephew Prahlada into sitting on a pyre. His devotion saved him, and she burned."),
         ("hands", "Forgive", "It is a day to forget and forgive, to end quarrels and mend what broke.")],
     "do": "Call someone you haven’t spoken to in a while. Colour is optional.",
     "ask": "Who would you put colour on first?",
     "src": [("Holi, Wikipedia", _W + "Holi")]},
    {"slugs": ("ugadi",), "home": ("telugu/", "ugadi"), "name": "Ugadi", "why": "Begin the year ready for every taste: sweet, bitter and the rest.", "see": "Mango leaves on the door, and a bowl of ugadi pachadi", "icon": "leaf",
     "layers": [
         ("pot", "Six tastes in one bowl", "Jaggery is joy and neem is sadness. Tamarind is challenge, chilli is anger or excitement, raw mango is surprise, and salt is balance."),
         ("book", "Hearing the year", "Families listen to the new year’s panchangam being read aloud."),
         ("sun", "The first day", "The name means the beginning of a new age or year. The Brahma Purana says Brahma began creation on this day.")],
     "do": "Make the pachadi, and have everyone taste all six before the sweets.",
     "ask": "Which taste was your last year?",
     "src": [("Ugadi, Wikipedia", _W + "Ugadi")]},
    {"slugs": ("ugadi-gudi-padwa",), "home": ("", "ugadi-gudi-padwa"), "name": "Ugadi and Gudi Padwa", "why": "Raise a flag to the new year, and take the bitter with the sweet.", "see": "Mango leaves on a door in the South, a bright gudi at a window in Maharashtra", "icon": "leaf",
     "layers": [
         ("flag", "The gudi", "A silk cloth on a tall bamboo, with neem, mango leaves and flowers, under a metal pot that signifies victory. It invites good luck in."),
         ("pot", "Bitter with sweet", "Neem and jaggery are eaten together, a reminder that a year brings both. Ugadi pachadi puts six tastes in one bowl."),
         ("sun", "The first day", "Ugadi means the beginning of a new age or year. The Brahma Purana says Brahma began creation on this day.")],
     "do": "Taste neem and jaggery together, or make the pachadi with all six tastes.",
     "ask": "Was your last year more jaggery or more neem?",
     "src": [("Ugadi, Wikipedia", _W + "Ugadi"), ("Gudhi Padwa, Wikipedia", _W + "Gudhi_Padwa")]},
]

BY_SLUG = {s: d for d in DIVES for s in d["slugs"]}

# small flat drawings on a 48 by 48 grid
ICONS = {
    "fire": '<path d="M24 5c3 8 12 12 12 23a12 12 0 0 1-24 0c0-6 4-8 5-13 3 2 4 4 4 7 3-4 4-10 3-17z" fill="#e4572e"/><path d="M24 24c2 4 6 6 6 11a6 6 0 0 1-12 0c0-4 4-6 6-11z" fill="#ffd166"/><path d="M9 43l30-4M9 39l30 4" stroke="#6b3d1e" stroke-width="3" stroke-linecap="round"/>',
    "broom": '<path d="M35 5L23 25" stroke="#8a5a2b" stroke-width="3.5" stroke-linecap="round"/><path d="M17 21l12 7c-1 7-6 13-12 16L7 38c5-4 8-10 10-17z" fill="#e9b44c"/><path d="M17 21l12 7" stroke="#b8261a" stroke-width="4" stroke-linecap="round"/>',
    "berries": '<path d="M24 6c-1 6-6 8-9 14M24 6c1 6 6 9 8 15" stroke="#3f7d3a" stroke-width="2.5" fill="none"/><circle cx="14" cy="26" r="8" fill="#b8261a"/><circle cx="33" cy="27" r="8" fill="#d9622b"/><circle cx="23" cy="37" r="8" fill="#93190f"/>',
    "sesame": '<path d="M7 25h34a17 17 0 0 1-34 0z" fill="#b8703a"/><g fill="#fff3d6" stroke="#8a5a2b"><ellipse cx="15" cy="21" rx="5" ry="4"/><ellipse cx="25" cy="18" rx="5" ry="4"/><ellipse cx="34" cy="21" rx="5" ry="4"/></g>',
    "sweets": '<path d="M5 34h38l-5 7H10z" fill="#c9a227"/><g fill="#d08c3e" stroke="#8a5a2b" stroke-width="1.5"><circle cx="15" cy="27" r="7"/><circle cx="33" cy="27" r="7"/><circle cx="24" cy="16" r="7"/></g><g fill="#fff3d6"><circle cx="13" cy="25" r="1.3"/><circle cx="17" cy="28" r="1.3"/><circle cx="31" cy="25" r="1.3"/><circle cx="35" cy="28" r="1.3"/><circle cx="22" cy="14" r="1.3"/><circle cx="26" cy="17" r="1.3"/></g>',
    "hands": '<path d="M24 20c-4-7-13-3-10 4 2 4 7 6 10 9 3-3 8-5 10-9 3-7-6-11-10-4z" fill="#e4572e"/><path d="M4 29c6 0 9 6 14 8h12c5-2 8-8 14-8-2 8-8 14-15 14H19C12 43 6 37 4 29z" fill="#c98a5b"/>',
    "home": '<path d="M7 24h34v19H7z" fill="#fff3d6" stroke="#6b3d1e" stroke-width="2"/><path d="M4 25L24 7l20 18z" fill="#b8261a"/><path d="M19 43V31h10v12z" fill="#6b3d1e"/>',
    "sun": '<g stroke="#f08a1d" stroke-width="3" stroke-linecap="round"><path d="M24 3v6M24 39v6M3 24h6M39 24h6M9 9l4 4M35 35l4 4M39 9l-4 4M13 35l-4 4"/></g><circle cx="24" cy="24" r="11" fill="#ffc531"/>',
    "kite": '<path d="M27 4l13 15-20 13L12 13z" fill="#e4572e"/><path d="M27 4l-7 28 20-13z" fill="#ffc531"/><path d="M20 32c-6 3 0 7-6 9s-6-1-8 3" stroke="#6b3d1e" stroke-width="2" fill="none"/>',
    "grain": '<path d="M24 45V14" stroke="#7a8f2a" stroke-width="3"/><g fill="#e0a526"><ellipse cx="24" cy="9" rx="4" ry="7"/><ellipse cx="16" cy="18" rx="3.6" ry="7" transform="rotate(-35 16 18)"/><ellipse cx="32" cy="18" rx="3.6" ry="7" transform="rotate(35 32 18)"/><ellipse cx="16" cy="29" rx="3.6" ry="7" transform="rotate(-35 16 29)"/><ellipse cx="32" cy="29" rx="3.6" ry="7" transform="rotate(35 32 29)"/></g>',
    "pot": '<path d="M13 15h22c-1-6-5-6-7-9-3 3-5 0-8 1s-6 3-7 8z" fill="#fffdf5" stroke="#d9c9a4" stroke-width="1.5"/><path d="M12 15h24l-2 6c7 4 8 22-4 23H18C6 43 7 25 14 21z" fill="#b5602a"/><path d="M10 30h28" stroke="#fff3d6" stroke-width="2.5" stroke-dasharray="3 3"/>',
    "arrow": '<path d="M8 40L36 12" stroke="#6b3d1e" stroke-width="3"/><path d="M42 6l-3 13-10-10z" fill="#5a6b78"/><path d="M6 34l8 8M10 30l8 8" stroke="#b8261a" stroke-width="3" stroke-linecap="round"/>',
    "cow": '<path d="M13 15C7 13 6 7 8 3c2 5 6 7 10 8M35 15c6-2 7-8 5-12-2 5-6 7-10 8" fill="#e4572e"/><path d="M13 14c3-4 19-4 22 0 3 8-3 15-4 22-2 7-12 7-14 0-1-7-7-14-4-22z" fill="#f6ead2" stroke="#6b3d1e" stroke-width="2"/><path d="M12 18l-8 3 7 5M36 18l8 3-7 5" fill="#e2c69b" stroke="#6b3d1e" stroke-width="2" stroke-linejoin="round"/><circle cx="18" cy="24" r="2" fill="#2a1608"/><circle cx="30" cy="24" r="2" fill="#2a1608"/><circle cx="24" cy="17" r="2.4" fill="#b8261a"/><path d="M19 36h10" stroke="#6b3d1e" stroke-width="2.5" stroke-linecap="round"/>',
    "hill": '<path d="M5 31C10 14 18 6 25 6s15 9 18 25z" fill="#5f9a4c"/><path d="M14 23c4-5 7 2 11-2s7 1 11 0" stroke="#3f7d3a" stroke-width="2.5" fill="none"/><path d="M24 31v12" stroke="#3a6ea5" stroke-width="5" stroke-linecap="round"/>',
    "vel": '<path d="M24 3c8 9 9 15 0 23-9-8-8-14 0-23z" fill="#d9a520" stroke="#93700f" stroke-width="1.5"/><path d="M24 26v19" stroke="#93700f" stroke-width="3.5" stroke-linecap="round"/><circle cx="24" cy="15" r="2.6" fill="#b8261a"/>',
    "flower": '<path d="M24 26v19" stroke="#5f9a4c" stroke-width="3"/><g fill="#ffc531"><circle cx="24" cy="9" r="6.5"/><circle cx="34" cy="16" r="6.5"/><circle cx="30" cy="27" r="6.5"/><circle cx="18" cy="27" r="6.5"/><circle cx="14" cy="16" r="6.5"/></g><circle cx="24" cy="19" r="5" fill="#d9622b"/>',
    "book": '<path d="M24 13c-5-5-12-5-19-4v28c7-1 14-1 19 4 5-5 12-5 19-4V9c-7-1-14-1-19 4z" fill="#fffdf5" stroke="#6b3d1e" stroke-width="2"/><path d="M24 13v28M10 17c3 0 6 0 9 2M10 24c3 0 6 0 9 2M38 17c-3 0-6 0-9 2M38 24c-3 0-6 0-9 2" stroke="#6b3d1e" stroke-width="2" fill="none"/>',
    "veena": '<path d="M12 36L38 8" stroke="#8a5a2b" stroke-width="5" stroke-linecap="round"/><circle cx="13" cy="35" r="9" fill="#c9782f" stroke="#6b3d1e" stroke-width="2"/><circle cx="35" cy="19" r="5.5" fill="#c9782f" stroke="#6b3d1e" stroke-width="2"/><path d="M12 33L37 7" stroke="#ffe9a8" stroke-width="1.3"/>',
    "moon": '<path d="M30 5a19 19 0 1 0 12 30A17 17 0 0 1 30 5z" fill="#f4e7bd" stroke="#c9a94a" stroke-width="1.5"/>',
    "leaf": '<path d="M24 45V22" stroke="#3f7d3a" stroke-width="3"/><path d="M24 26C14 20 14 9 24 3c10 6 10 17 0 23z" fill="#5f9a4c"/><path d="M22 34C12 36 6 30 5 21c9-1 16 4 17 13zM26 34c10 2 16-4 17-13-9-1-16 4-17 13z" fill="#7bb661"/>',
    "poison": '<path d="M9 14h30c0 12-6 19-15 19S9 26 9 14z" fill="#c9a227"/><ellipse cx="24" cy="14" rx="15" ry="4.5" fill="#3a5fa5"/><path d="M24 33v7M15 43h18" stroke="#93700f" stroke-width="4" stroke-linecap="round"/>',
    "lamp": '<path d="M24 4c5 6 6 10 3 14-2 2-5 2-7 0-2-4 0-8 4-14z" fill="#ffc531" stroke="#f08a1d" stroke-width="1.5"/><path d="M5 23h38c-2 11-9 17-19 17S7 34 5 23z" fill="#b5602a"/><path d="M5 23h38" stroke="#7c3b14" stroke-width="3" stroke-linecap="round"/>',
    "colour": '<circle cx="17" cy="17" r="12" fill="#e6397c"/><circle cx="32" cy="18" r="10" fill="#ffc531"/><circle cx="20" cy="33" r="10" fill="#2a9d8f"/><circle cx="35" cy="33" r="8" fill="#7b4bb7"/>',
    "flag": '<path d="M14 46V9" stroke="#8a5a2b" stroke-width="3.5"/><path d="M14 13c9 3 16-1 24 2l-5 9 4 11c-8-3-15 1-23-2z" fill="#e4572e"/><path d="M9 4h10l-2 8h-6z" fill="#c9a227"/>',
}
assert all(i in ICONS for d in DIVES for i in [d["icon"], *(x[0] for x in d["layers"])])
