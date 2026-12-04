"""Contexte des prochains matchs : absences importantes, équipes remaniées, matchs sans enjeu.

Rempli à chaque mise à jour (voir UPDATE.md, étape « Contexte »). Ne jamais inventer : chaque entrée cite sa source.
Clés : noms des équipes exactement comme dans raw/<championnat>.txt.
  lvl = "alerte" : le pronostic du modèle est faussé (ex. buteur et meneur du favori forfaits, équipe B alignée) ;
                   le match est retiré des paris verts, des tickets et des jackpots.
  lvl = "info"   : à savoir, sans effet sur les propositions (ex. un titulaire incertain).
"""
CHECKED_AT = "2026-12-04T08:50"   # date et heure de Paris de la dernière vérification
CONTEXT = {
 "l1": {
    ('Toulouse', 'Paris Saint Germain'): {"lvl": 'info', "why": 'PSG : Kvaratskhelia et Doué probablement out pour la saison (ligaments croisés), Nuno Mendes touché, Longoni incertain ; Toulouse : Nicolaisen incertain', "src": 'https://www.sportsmole.co.uk/football/toulouse/preview/toulouse-vs-psg-prediction-team-news-lineups_610307.html'},
 },
 "pl": {}, "liga": {}, "sa": {}, "bl": {}, "dfb": {}, "cit": {},
 "ucl": {}, "uel": {}, "uecl": {},
}
