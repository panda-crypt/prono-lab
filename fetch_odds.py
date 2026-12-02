#!/usr/bin/env python3
"""Relevé commun des cotes 1N2 (The Odds API), publié dans data.json pour toutes les applications.

La clé est celle du propriétaire, rangée dans les secrets du dépôt GitHub (ODDS_API_KEY) : elle n'apparaît ni dans le dépôt
ni dans l'application. Sans clé, le script ne fait rien. Lancé par .github/workflows/fetch-leagues.yml (deux fois par jour).

Mêmes requêtes que l'application (app.html, refreshLive) : région « eu », marché h2h, compétitions qui jouent dans les
3 prochains jours seulement (1 crédit par compétition). Réserve : on s'arrête quand il reste moins de ODDS_RESERVE crédits,
pour laisser des crédits à l'actualisation manuelle depuis le téléphone.

Résultat : raw/odds_feed.json = {"at": heure de Paris, "remaining": crédits restants, "leagues": {clé: [matchs du fournisseur]}}.
L'application associe elle-même les noms d'équipes (liveEntries), comme pour un relevé fait depuis le téléphone.
"""
import json, os, sys, pathlib, datetime as dt, urllib.request, urllib.error, urllib.parse
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "raw" / "odds_feed.json"
API = "https://api.the-odds-api.com/v4"
SPORT_KEYS = {"l1": "soccer_france_ligue_one", "pl": "soccer_epl", "liga": "soccer_spain_la_liga", "sa": "soccer_italy_serie_a",
              "bl": "soccer_germany_bundesliga", "ucl": "soccer_uefa_champs_league", "uel": "soccer_uefa_europa_league",
              "uecl": "soccer_uefa_europa_conference_league", "cdf": "soccer_france_coupe_de_france", "fac": "soccer_fa_cup",
              "efl": "soccer_england_efl_cup", "cdr": "soccer_spain_copa_del_rey", "cit": "soccer_italy_coppa_italia",
              "dfb": "soccer_germany_dfb_pokal"}
DAYS = 3
RESERVE = int(os.environ.get("ODDS_RESERVE", "60"))

def main():
    key = os.environ.get("ODDS_API_KEY", "").strip()
    if not key:
        print("ODDS_API_KEY absente : pas de relevé commun des cotes"); return
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    now_utc = dt.datetime.now(dt.timezone.utc)
    paris = now_utc.astimezone(ZoneInfo("Europe/Paris"))
    now_s, end_s = paris.strftime("%Y-%m-%dT%H:%M"), (paris + dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M")
    todo = [lg for lg in SPORT_KEYS if lg in data["leagues"]
            and any("s" not in m and now_s < m["d"] <= end_s for m in data["leagues"][lg]["matches"])]
    prev = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    out = {"at": paris.strftime("%Y-%m-%dT%H:%M"), "remaining": prev.get("remaining"), "leagues": {}}
    fmt = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ")
    for lg in todo:
        if out["remaining"] is not None and out["remaining"] < RESERVE:
            print(f"::warning::plus que {out['remaining']} crédits : relevé arrêté (réserve {RESERVE})"); break
        q = urllib.parse.urlencode({"apiKey": key, "regions": "eu", "markets": "h2h", "oddsFormat": "decimal", "dateFormat": "iso",
                                    "commenceTimeFrom": fmt(now_utc), "commenceTimeTo": fmt(now_utc + dt.timedelta(days=DAYS))})
        try:
            with urllib.request.urlopen(f"{API}/sports/{SPORT_KEYS[lg]}/odds/?{q}", timeout=30) as r:
                rem = r.headers.get("x-requests-remaining")
                evs = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            rem = e.headers.get("x-requests-remaining") if e.headers else None
            if rem not in (None, ""): out["remaining"] = int(float(rem))
            if e.code in (404, 422): continue                   # compétition hors saison chez le fournisseur
            print(f"::warning::The Odds API {lg} : erreur {e.code}");
            if e.code in (401, 429): break
            continue
        except Exception as e:
            print(f"::warning::The Odds API {lg} : {e}"); continue
        if rem not in (None, ""): out["remaining"] = int(float(rem))
        # on ne garde que le nécessaire : équipes, heure, cotes 1N2 de chaque bookmaker
        out["leagues"][lg] = [{"home_team": e["home_team"], "away_team": e["away_team"], "commence_time": e["commence_time"],
                               "bookmakers": [{"key": b["key"], "title": b.get("title", ""),
                                               "markets": [{"key": "h2h", "outcomes": [{"name": o["name"], "price": o["price"]} for o in mk["outcomes"]]}
                                                           for mk in b.get("markets", []) if mk.get("key") == "h2h"]}
                                              for b in e.get("bookmakers", [])]}
                              for e in evs]
        print(f"{lg} : {len(evs)} matchs, {out['remaining']} crédits restants")
    if not out["leagues"]:
        print("aucune cote relevée : relevé précédent conservé"); return
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

if __name__ == "__main__":
    main()
