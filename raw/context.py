"""Contexte des prochains matchs : absences importantes, équipes remaniées, matchs sans enjeu.

Rempli à chaque mise à jour (voir UPDATE.md, étape « Contexte »). Ne jamais inventer : chaque entrée cite sa source.
Clés : noms des équipes exactement comme dans raw/<championnat>.txt.
  lvl = "alerte" : le pronostic du modèle est faussé (ex. buteur et meneur du favori forfaits, équipe B alignée) ;
                   le match est retiré des paris verts, des tickets et des jackpots.
  lvl = "info"   : à savoir, sans effet sur les propositions (ex. un titulaire incertain).
"""
CHECKED_AT = "2026-12-09T10:40"   # date et heure de Paris de la dernière vérification
CONTEXT = {
 "l1": {}, "pl": {}, "liga": {}, "sa": {}, "bl": {}, "dfb": {}, "cit": {},
 "ucl": {
    ('Arsenal', 'Real Madrid'): {"lvl": 'info', "why": 'Arsenal : Saka (quadriceps) et Zubimendi (ischio-jambiers) forfaits ; aucune absence listée côté Real Madrid', "src": 'https://www.sportsmole.co.uk/football/arsenal/champions-league/injuries-and-suspensions/saka-zubimendi-updates-arsenal-injury-suspension-list-vs-real-madrid_610637.html'},
    ('Liverpool', 'Porto'): {"lvl": 'info', "why": 'Liverpool : Ekitiké, Gravenberch, Leoni et Bradley (genou, peut-être de retour) absents selon UEFA ; Porto : aucune absence listée', "src": 'https://www.uefa.com/uefachampionsleague/news/02ac-223fe667cad3-596597a381b6-1000--champions-league-predicted-line-ups-matchday-6-team-news-/'},
    ('Borussia Dortmund', 'Inter'): {"lvl": 'info', "why": 'Inter : Bastoni, Çalhanoğlu et Carlos Augusto absents selon UEFA ; Dortmund : Inácio, Kaba et Reggiani absents', "src": 'https://www.uefa.com/uefachampionsleague/news/02ac-223fe667cad3-596597a381b6-1000--champions-league-predicted-line-ups-matchday-6-team-news-/'},
 },
 "uel": {}, "uecl": {},
}
