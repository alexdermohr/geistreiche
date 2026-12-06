"""Original curated vocabulary, not an external dictionary. Center first."""
from content import LETTERS, WORD_DISPLAY
NEW = [
  [
    "ETROMPN",
    "Trompeten",
    "Trompete Trompeten Note Noten Rente Renten Tonne Tonnen Tee Teer Meer Meere Meter Meteor Meteore Tempo Torte Torten Ente Enten Ernte Ernten Oper Opern Rennen Nomen Pore Poren Motte Motten enorm treten Treppe Treppen"
  ],
  [
    "ESCHNAM",
    "Schneemann",
    "Schnee Schneemann Mensch Menschen Name Namen Nase Nasen Hase Hasen Henne Hennen sehen sehe sahen nehmen nehme ahnen ahne essen esse Asche Masche Maschen machen mache Achse Achsen nennen nenne Schamane Schamanen"
  ],
  [
    "ESCHNID",
    "schneiden",
    "schneide schneiden Schnee Eis Eiche Eichen Eidechse Eidechsen Heide Seide Seiden scheinen scheine Schein Scheine Deich Deiche Deichen See Seen sehe sehen seien dessen essen esse nein eins ein eines diese dies dienen diene"
  ],
  [
    "EBLUMNT",
    "Blumenbeet",
    "Beet Beete Betten Bett Blume Blumen Blumenbeet Blumenbeete Bulle Bullen Ente Enten Eule Eulen Leute Leben lebe lebt lebten Nebel Nebeln Beule Beulen unten"
  ],
  [
    "EAPFLST",
    "Apfelsaft",
    "Apfel Apfelsaft Affe alle alles alte elf Elfe Falle Falte faltet faltete fest Feste Latte lese lest lasse Tafel Taste Tasse"
  ],
  [
    "EGARTNO",
    "Gartentor",
    "Garten Gartentor Tore Toren Tage Tagen Tangente Arten Ernte Ernten erntet erntete Regen regnet regnete Rente Renten Rate Raten Ratte Ratten Tante Tanten Tanne Tannen Torte Torten Note Noten"
  ],
  [
    "ERGNBOS",
    "Regenbogens",
    "Regenbogen Regenbogens Regen Regens Berg Berge Bergen Besen Bogen Bogens besser See Seen Segen Rose Rosen Sonne Sonnen Robbe Robben"
  ],
  [
    "IBLDERS",
    "Bilderserie",
    "Bild Bilder Bildes Bilderserie Dieb Diebe Diebes die dies diese dieser dir drei Brei Eis Reis Reise Lied Lieder Liedes lieb Liebe lieber Sieb Siebe sie Seil Seile Silber"
  ],
  [
    "AWSERHN",
    "Wasserhahn",
    "Wasser Wasserhahn Waren Ware wahr wahre wahren warnen Hase Hasen Hahn Haar Haare Nase Nasen nass nasse nassen nasser Rasen"
  ],
  [
    "IPRATEN",
    "Piraten",
    "Pirat Piraten Tier Tiere Tieren Tinte Tinten Tritt Tritte trainieren trainiert trainiere Papier Papiere Papieren ein eine einer einen nein nie rein reiten Reiter Ritt ritt Piratin"
  ],
  [
    "AFLSCHE",
    "Flasche",
    "Flasche flach flache Fach Affe Aal Aale Asche Hase Schlaf schlafe Schale Schaf Schafe Schal Schals Saal Falle alle alles Lache lache"
  ]
]
FLOWERS=[(LETTERS,'Sternkarte',WORD_DISPLAY)]+[(letters,pangram,words.split()) for letters,pangram,words in NEW]
display={}
for letters,pangram,words in FLOWERS:
    assert len(set(letters))==7
    assert len({w.lower() for w in words})>=20
    assert pangram.lower() in {w.lower() for w in words}
    assert set(pangram.upper())==set(letters)
    for w in words:
        assert len(w)>=3 and letters[0] in w.upper() and set(w.upper())<=set(letters), (letters,w)
        display.setdefault(w.lower(),w)
ALL_WORDS=sorted(display)
ALL_DISPLAY=[display[w] for w in ALL_WORDS]
