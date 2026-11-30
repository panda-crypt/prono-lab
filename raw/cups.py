"""Coupes nationales des 5 grands pays (voir UPDATE.md, étape « Coupes nationales »).

Un fichier raw/cup_<clé>.txt par coupe, heures de Paris (#tz=paris) :
  D Mon YYYY|HH:MM|Domicile|Extérieur|score|n
  - score : score à la fin du temps réglementaire (90 minutes, prolongation et tirs au but NON comptés : c'est ce qui
    règle les paris 1N2), « 1-1 » ou « 1-1 (0-1) » avec la mi-temps ; vide si non joué ;
  - n : « n » si le match se joue sur terrain neutre (finale, demi-finales de FA Cup…), sinon rien.
Seuls les matchs entre deux équipes suivies par l'application sont saisis (5 grands championnats et divisions
inférieures suivies) ; les matchs contre un club non suivi (3e division, amateurs…) sont ignorés.
Noms : exactement ceux des championnats (raw/<championnat>.txt pour les 5 grands, fd/ pour les autres).
"""
# clé : (nom affiché, pays, championnats où chercher les équipes, du plus haut au plus bas)
CUPS = {
    "cdf": ("Coupe de France", "France", ["l1", "l2"]),
    "fac": ("FA Cup", "Angleterre", ["pl", "champ", "eng3", "eng4"]),
    "efl": ("Coupe de la Ligue anglaise", "Angleterre", ["pl", "champ", "eng3", "eng4"]),
    "cdr": ("Copa del Rey", "Espagne", ["liga", "liga2"]),
    "cit": ("Coppa Italia", "Italie", ["sa", "sb"]),
    "dfb": ("Coupe d'Allemagne", "Allemagne", ["bl", "bl2"]),
}
# Cotes relevées à la main (facultatif) : {"dfb": {("Domicile","Extérieur"): {"1x2": ("Bookmaker", [c1, cN, c2])}}}
# ODDS_AT : date du relevé (AAAA-MM-JJ). Effacer les cotes des matchs joués.
ODDS_AT = "2026-11-30"
ODDS = {
    "dfb": {   # oddsportal.com, page de la Coupe d'Allemagne (relevé du 30/11, bookmaker non affiché) ; Stuttgart-Dresde : wettfreunde.net (bet365)
        ("VfB Stuttgart", "Dresden"): {"1x2": ("bet365", [1.25, 5.75, 9.00])},
        ("Holstein Kiel", "FC Köln"): {"1x2": ("oddsportal", [3.90, 4.00, 1.82])},
        ("Borussia Mönchengladbach", "Darmstadt"): {"1x2": ("oddsportal", [1.46, 5.00, 6.25])},
        ("FC Bayern München", "Hertha"): {"1x2": ("oddsportal", [1.32, 7.00, 7.50])},
        ("Kaiserslautern", "SC Freiburg"): {"1x2": ("oddsportal", [5.00, 4.33, 1.60])},
        ("Bayer 04 Leverkusen", "RB Leipzig"): {"1x2": ("oddsportal", [1.98, 4.10, 3.50])},
        ("Bochum", "FC Augsburg"): {"1x2": ("oddsportal", [3.25, 3.75, 2.15])},
        ("Eintracht Frankfurt", "Borussia Dortmund"): {"1x2": ("oddsportal", [3.50, 4.00, 1.95])},
    },
    "cit": {   # oddsportal.com, page de la Coppa Italia (relevé du 30/11)
        ("Inter", "Genoa"): {"1x2": ("oddsportal", [1.24, 6.50, 11.50])},
        ("Como", "Cremonese"): {"1x2": ("oddsportal", [1.20, 7.00, 12.00])},
        ("Juventus", "Sassuolo"): {"1x2": ("oddsportal", [1.30, 5.50, 10.00])},
    },
}
SOURCES = [
    ["rfef.es — Copa del Rey, jours et horaires du 2e tour (communiqué du 23/11)", "https://rfef.es/es/noticias/establecidos-los-dias-horarios-y-canales-nacionales-de-la-segunda-eliminatoria-de-copa"],
    ["oddsportal — cotes 1N2 des 8es de Coupe d'Allemagne et de Coppa Italia (relevé du 30/11)", "https://www.oddsportal.com/football/germany/dfb-pokal/"],
    ["dfb.de — Coupe d'Allemagne, horaires des 8es de finale (1-2/12, article du 4/11 ; recoupé sur bundesliga.com)", "https://www.dfb.de/news/drei-achtelfinalspiele-live-im-free-tv"],
    ["inter.it — Coppa Italia, dates et horaires des 8es de finale (recoupé sur juventus.com)", "https://www.inter.it/it/notizie/tabellone-coppa-italia-2026-2027"],
    ["dfb.de — Coupe d'Allemagne, horaires du 2e tour", "https://www.dfb.de/news/das-sind-die-zeitgenauen-ansetzungen-der-zweiten-pokalrunde"],
    ["dave.sport — Coupe de la Ligue anglaise, 4e tour", "https://dave.sport/news/carabao-cup-fixtures-tv/"],
    ["OLBG — cotes bet365 du 4e tour de la Coupe de la Ligue anglaise (relevé du 27/10)", "https://www.olbg.com/news/carabao-cup-fourth-round-odds-betting-sites-can-barely-separate-liverpool-and-chelsea-carabao-cup-fourth-round"],
]
