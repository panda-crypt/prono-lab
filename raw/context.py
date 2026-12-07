"""Contexte des prochains matchs : absences importantes, équipes remaniées, matchs sans enjeu.

Rempli à chaque mise à jour (voir UPDATE.md, étape « Contexte »). Ne jamais inventer : chaque entrée cite sa source.
Clés : noms des équipes exactement comme dans raw/<championnat>.txt.
  lvl = "alerte" : le pronostic du modèle est faussé (ex. buteur et meneur du favori forfaits, équipe B alignée) ;
                   le match est retiré des paris verts, des tickets et des jackpots.
  lvl = "info"   : à savoir, sans effet sur les propositions (ex. un titulaire incertain).
"""
CHECKED_AT = "2026-12-07T10:40"   # date et heure de Paris de la dernière vérification
CONTEXT = {
 "l1": {}, "pl": {}, "liga": {}, "sa": {}, "bl": {}, "dfb": {}, "cit": {},
 "ucl": {
    ('FC Barcelona', 'Manchester City'): {"lvl": 'alerte', "why": 'Barcelone : Yamal (ischio-jambiers, absent jusqu\'à fin 2026), De Jong (mollet, absent le reste de l\'année) et Christensen (muscle) forfaits ; Pedri et Cancelo incertains ; City : Kovacic incertain', "src": 'https://www.sportsmole.co.uk/football/barcelona/champions-league/injuries-and-suspensions/yamal-de-jong-updates-barcelona-injury-suspension-list-vs-man-city_610604.html'},
    ('Manchester United', 'RB Leipzig'): {"lvl": 'alerte', "why": 'Man United : Yoro, Ugarte, Rashford, Baleba et Sesko forfaits, Tielemans suspendu', "src": 'https://www.sportsmole.co.uk/football/man-utd/injury-news/injuries-and-suspensions/yoro-baleba-sesko-latest-man-united-injury-suspension-list-vs-leipzig_610613.html'},
    ('FC Bayern München', 'Slavia Praha'): {"lvl": 'alerte', "why": 'Bayern : Kane, Neuer, Musiala, Davies, Gnabry, Laimer et Saibari forfaits, Upamecano à évaluer', "src": 'https://www.sportsmole.co.uk/football/bayern-munich/champions-league/preview/bayern-vs-slavia-prague-prediction-team-news-lineups_610642.html'},
    ('AEK Athens', 'Galatasaray'): {"lvl": 'alerte', "why": 'Galatasaray : Osimhen (opéré du genou) et Leao (ischio-jambiers) forfaits, gardien Guvenc blessé selon la presse ; AEK : Koita suspendu', "src": 'https://www.sportsmole.co.uk/football/aek-athens/champions-league/preview/aek-athens-vs-galatasaray-prediction-team-news-lineups_610658.html'},
    ('Arsenal', 'Real Madrid'): {"lvl": 'info', "why": 'Arsenal : Saka (quadriceps) et Zubimendi (ischio-jambiers) forfaits ; aucune absence listée côté Real Madrid', "src": 'https://www.sportsmole.co.uk/football/arsenal/champions-league/injuries-and-suspensions/saka-zubimendi-updates-arsenal-injury-suspension-list-vs-real-madrid_610637.html'},
 },
 "uel": {}, "uecl": {},
}
