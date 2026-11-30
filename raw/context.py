"""Contexte des prochains matchs : absences importantes, équipes remaniées, matchs sans enjeu.

Rempli à chaque mise à jour (voir UPDATE.md, étape « Contexte »). Ne jamais inventer : chaque entrée cite sa source.
Clés : noms des équipes exactement comme dans raw/<championnat>.txt.
  lvl = "alerte" : le pronostic du modèle est faussé (ex. buteur et meneur du favori forfaits, équipe B alignée) ;
                   le match est retiré des paris verts, des tickets et des jackpots.
  lvl = "info"   : à savoir, sans effet sur les propositions (ex. un titulaire incertain).
"""
CHECKED_AT = "2026-11-30T08:50"   # date et heure de Paris de la dernière vérification
CONTEXT = {
 "l1": {},
 "pl": {
    ('Liverpool', 'Sunderland'): {"lvl": 'alerte', "why": 'Liverpool : Ekitike et Gakpo forfaits, Leoni et Bradley absents, Gravenberch très incertain', "src": 'https://www.sportsmole.co.uk/football/liverpool/injury-news/injuries-and-suspensions/anyone-back-for-iraola-liverpool-injury-suspension-list-vs-sunderland_610153.html'},
    ('Brentford', 'Arsenal'): {"lvl": 'alerte', "why": 'Arsenal : Saka et Zubimendi forfaits (Raya de retour) ; Brentford sans Igor Thiago (suspendu), Collins, Henry, Hickey', "src": 'https://www.thestatszone.com/brentford-vs-arsenal-preview-team-news-prediction-243439'},
    ('Newcastle United', 'Manchester United'): {"lvl": 'info', "why": 'MU : Maguire suspendu, Sesko, Baleba et Ugarte blessés, Rashford incertain', "src": 'https://www.sportsmole.co.uk/football/man-utd/injury-news/injuries-and-suspensions/maguire-out-sesko-rashford-latest-man-united-injury-suspension-list-vs-newcastle_610118.html'},
    ('AFC Bournemouth', 'Brighton & Hove Albion'): {"lvl": 'info', "why": 'Brighton : Boscagli et Costinha suspendus, Mitoma et Ferguson blessés, Dunk incertain ; Bournemouth sans Kluivert (exclu)', "src": 'https://premierleaguenewsnow.com/2026/11/30/brighton-predicted-lineup-bournemouth-struijk/'},
    ('Aston Villa', 'Everton'): {"lvl": 'info', "why": 'Everton : Tarkowski suspendu ; Villa sans Onana ni Ruggeri', "src": 'https://www.thestatszone.com/aston-villa-vs-everton-preview-team-news-prediction-243435'},
    ('Tottenham Hotspur', 'Fulham'): {"lvl": 'info', "why": 'Tottenham : Simons, Odobert, Mudryk, Savinho et Tel absents ; Fulham : Andersen et Smith Rowe incertains', "src": 'https://www.thestatszone.com/tottenham-vs-fulham-preview-team-news-prediction-243471'},
    ('Manchester City', 'Leeds United'): {"lvl": 'info', "why": 'City : Semenyo incertain (retour de blessure)', "src": 'https://www.sportsmole.co.uk/football/man-city/injury-news/injuries-and-suspensions/will-semenyo-finally-return-man-city-injury-list-for-leeds-clash_610166.html'},
 },
 "liga": {
    ('Real Sociedad', 'Real Madrid'): {"lvl": 'info', "why": 'Real : Bellingham suspendu, Rodrygo, Endrick et Asencio absents, Alexander-Arnold incertain', "src": 'https://www.ysscores.com/en/news/14108663/bellingham-misses-sociedad-clash-and-this-is-the-truth-about-konat%C3%A9s-suspension'},
    ('FC Barcelona', 'Atlético Madrid'): {"lvl": 'info', "why": 'Atlético : Lookman et Sørloth blessés, Pubill suspendu ; Barça sans Marc Bernal, De Jong touché', "src": 'https://www.forbes.com/sites/samleveridge/2026/11/29/atltico-madrid-expected-lineup-and-team-news-vs-fc-barcelona-la-liga/'},
    ('Espanyol', 'Getafe'): {"lvl": 'info', "why": 'Getafe : Djené suspendu, Boselli et Abqar incertains ; Espanyol sans Kike García ni Riedel (suspendu)', "src": 'https://www.futbolfantasy.com/partidos/22556-espanyol-getafe'},
 },
 "sa": {
    ('Cagliari', 'AC Milan'): {"lvl": 'info', "why": 'Milan : Modrić, Loftus-Cheek, Saelemaekers, Pavlović et Gabbia absents', "src": 'https://www.tuttosport.com/news/calcio/serie-a/2026/11/30-152892269/cagliari-milan_probabili_formazioni_aggiornate_orario_e_dove_vedere_in_tv_e_streaming_la_serie_a'},
    ('Lecce', 'Atalanta'): {"lvl": 'info', "why": 'Atalanta : Carnesecchi, Hien, Kossounou et Raspadori absents', "src": 'https://www.tuttosport.com/news/calcio/serie-a/2026/11/30-152892074/lecce-atalanta_probabili_formazioni_aggiornate_e_diretta_dove_si_vede_in_tv_e_streaming'},
 },
 "bl": {},
 "dfb": {
    ('FC Bayern München', 'Hertha'): {"lvl": 'alerte', "why": 'Bayern : Kane, Musiala et Neuer absents, Laimer et Olise incertains, Urbig dans les buts', "src": 'https://www.buli-tipphilfe.de/sportwetten-tipps/bayern-hertha-wett-tipp-prognose-dfb-pokal-2026-27'},
    ('Eintracht Frankfurt', 'Borussia Dortmund'): {"lvl": 'info', "why": 'Dortmund : Can, Inácio et Lerma absents, Guirassy incertain ; Francfort : Uzun incertain', "src": 'https://tipsterio.de/sportwetten-tipps/eintracht-frankfurt-vs-borussia-dortmund-wett-tipp-prognose-02-12-2026'},
    ('Bayer 04 Leverkusen', 'RB Leipzig'): {"lvl": 'info', "why": 'Gardiens de coupe attendus (Blaswich à Leverkusen) ; Leipzig sans Lukeba ni Ouédraogo', "src": 'https://tipsterio.de/sportwetten-tipps/bayer-leverkusen-vs-rb-leipzig-wett-tipp-prognose-02-12-2026'},
    ('Borussia Mönchengladbach', 'Darmstadt'): {"lvl": 'info', "why": 'Gladbach : Sander suspendu, Kleindienst pas prêt à débuter, changement de gardien attendu', "src": 'https://www.gladbachtotal.de/gladbach-vs-darmstadt-aufstellung-wer-darf-im-dfb-pokal-von-beginn-an-ran/'},
    ('Holstein Kiel', 'FC Köln'): {"lvl": 'info', "why": 'Köln : Dallinga, Skhiri et 4 autres absents, gardien Schwäbe incertain', "src": 'https://tipsterio.de/sportwetten-tipps/holstein-kiel-vs-1-fc-koeln-wett-tipp-prognose-01-12-2026'},
 },
 "cit": {
    ('Inter', 'Genoa'): {"lvl": 'info', "why": 'Inter : large turnover annoncé par la presse (non confirmé par Chivu) ; Bastoni, Çalhanoğlu et Bonny absents', "src": 'https://www.linterista.it/probabili-formazioni/coppa-italia-difesa-esperienza-stones-chance-giovani-204841'},
    ('Juventus', 'Sassuolo'): {"lvl": 'info', "why": 'Juve : K. Thuram et Locatelli absents, Yıldız incertain', "src": 'https://pensebet.com/pronostic-juventus-sassuolo-coppa-italia-29-11-2026/'},
 },
 "ucl": {}, "uel": {}, "uecl": {},
}
