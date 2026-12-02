"""Assemble data.json for Prono Lab from raw/*.txt (results + fixtures) and raw/meta.py.

Raw line format: "D Mon YYYY|HH:MM|Home|Away|score"  (time = UK local, Paris = UK + 1h; empty score = not played;
score "2-1" or "2-1 (1-0)" with the half-time score in brackets when the source gives it)
"""
import json, sys, csv, datetime as dt, importlib.util, pathlib

ROOT = pathlib.Path(__file__).parent
def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "raw" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
meta = _load("meta")
euro = _load("euro")
cups = _load("cups")
context = _load("context")

def parse(lg):
    out, shift = [], 1          # par défaut : heure du Royaume-Uni (+1 h pour Paris)
    for ln in (ROOT / "raw" / f"{lg}.txt").read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        if ln.startswith("#"):
            if "tz=paris" in ln: shift = 0
            continue
        d, t, h, a, s, flag = (ln.split("|") + ["", ""])[:6]
        when = dt.datetime.strptime(f"{d.strip()} {t.strip()}", "%d %b %Y %H:%M") + dt.timedelta(hours=shift)
        m = {"d": when.strftime("%Y-%m-%dT%H:%M"), "h": h.strip(), "a": a.strip()}
        if flag.strip() == "n": m["n"] = 1      # terrain neutre (coupes : finales, certaines demi-finales)
        s = s.strip().replace("–", "-")
        if s:
            # score final, suivi éventuellement du score à la mi-temps entre parenthèses : « 2-1 (1-0) »
            ft, _, ht = s.partition("(")
            hs, as_ = ft.strip().split("-")
            m["s"] = [int(hs), int(as_)]
            if ht.strip():
                hh, ha = ht.strip(" )").split("-")
                m["ht"] = [int(hh), int(ha)]
                assert m["ht"][0] <= m["s"][0] and m["ht"][1] <= m["s"][1], f"{lg}: score mi-temps incohérent {ln}"
        out.append(m)
    out.sort(key=lambda m: m["d"])
    return out

def attach_odds(lg, matches, odds, odds_at):
    for (h, a), spec in odds.items():
        hit = [m for m in matches if m["h"] == h and m["a"] == a and "s" not in m]
        if not hit:
            print(f"  ! {lg}: cote ignorée (match joué ou absent) {h}-{a}")
            continue
        # spec = (bookmaker, [1, N, 2])  ou  {"1x2": (bk, [1,N,2]), "ou": (bk, [plus 2,5, moins 2,5]), "btts": (bk, [oui, non])}
        if isinstance(spec, tuple):
            spec = {"1x2": spec}
        od = {"at": odds_at}
        if "1x2" in spec:
            od["bk"], od["o"] = spec["1x2"][0], list(spec["1x2"][1]); assert len(od["o"]) == 3
        for key in ("ou", "btts"):
            if key in spec:
                bk, o = spec[key]; assert len(o) == 2
                od[key] = {"bk": bk, "o": list(o)}
        assert all(x > 1 for x in od.get("o", []) + sum((od[k]["o"] for k in ("ou", "btts") if k in od), []))
        hit[0]["odds"] = od

def attach_context(lg, matches):
    for (h, a), c in context.CONTEXT.get(lg, {}).items():
        hit = [m for m in matches if m["h"] == h and m["a"] == a and "s" not in m]
        if not hit:
            print(f"  ! {lg}: contexte ignoré (match joué ou absent) {h}-{a}")
            continue
        assert c.get("lvl") in ("alerte", "info") and c.get("why") and str(c.get("src", "")).startswith("http"), f"contexte incomplet {lg} {h}-{a}"
        hit[0]["ctx"] = {"lvl": c["lvl"], "why": c["why"], "src": c["src"], "at": context.CHECKED_AT}

# ---------- Autres championnats européens : football-data.co.uk (fd/), mis à jour chaque jour par une tâche GitHub ----------
FD = {  # code: (clé, nom affiché, pays)
    "E1": ("champ", "Championship", "Angleterre"), "E2": ("eng3", "League One", "Angleterre"), "E3": ("eng4", "League Two", "Angleterre"),
    "SC0": ("sco", "Premiership écossaise", "Écosse"), "SC1": ("sco2", "Championship écossais", "Écosse"),
    "D2": ("bl2", "2. Bundesliga", "Allemagne"), "I2": ("sb", "Serie B", "Italie"), "SP2": ("liga2", "LaLiga 2", "Espagne"),
    "F2": ("l2", "Ligue 2", "France"), "N1": ("ere", "Eredivisie", "Pays-Bas"), "B1": ("bel", "Pro League", "Belgique"),
    "P1": ("por", "Liga Portugal", "Portugal"), "T1": ("tur", "Süper Lig", "Turquie"), "G1": ("gre", "Super League", "Grèce"),
}
FD_SEASON, FD_PREV = "2627", "2526"
def _rows(path):
    if not path.exists(): return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [r for r in csv.DictReader(f) if r.get("HomeTeam") and r.get("AwayTeam")]
def _fd_when(r):
    # heure du Royaume-Uni → Paris (+1 h toute l'année : les deux pays changent d'heure le même jour)
    t = (r.get("Time") or "15:00").strip() or "15:00"
    return (dt.datetime.strptime(r["Date"].strip(), "%d/%m/%Y") + dt.timedelta(hours=int(t[:2]) + 1, minutes=int(t[3:5]))).strftime("%Y-%m-%dT%H:%M")
def _num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def fixtures_at(now_paris):
    """Date (AAAA-MM-JJ) à laquelle le contenu actuel de fd/fixtures.csv a été vu pour la première fois.
    Les cotes de ce fichier datent de sa publication, pas de la reconstruction de data.json : l'empreinte
    fd/fixtures.stamp.json garde la date tant que le fichier ne change pas (règle des 72 h de l'application)."""
    import hashlib
    f, st = ROOT / "fd" / "fixtures.csv", ROOT / "fd" / "fixtures.stamp.json"
    if not f.exists(): return None
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    prev = json.loads(st.read_text(encoding="utf-8")) if st.exists() else {}
    if prev.get("sha256") == sha and prev.get("at"):
        return prev["at"][:10]
    st.write_text(json.dumps({"sha256": sha, "at": now_paris}, ensure_ascii=False) + "\n", encoding="utf-8")
    return now_paris[:10]

# Cotes des 5 grands championnats tirées du même fixtures.csv (codes football-data → clés et noms statz.ai)
FD_BIG = {"E0": "pl", "F1": "l1", "SP1": "liga", "I1": "sa", "D1": "bl"}
FD_ALIAS = {   # nom football-data → nom statz.ai (les noms identiques n'ont pas besoin d'y figurer)
    "pl": {"Bournemouth": "AFC Bournemouth", "Brighton": "Brighton & Hove Albion", "Coventry": "Coventry City", "Hull": "Hull City",
           "Ipswich": "Ipswich Town", "Leeds": "Leeds United", "Man City": "Manchester City", "Man United": "Manchester United",
           "Newcastle": "Newcastle United", "Nott'm Forest": "Nottingham Forest", "Tottenham": "Tottenham Hotspur"},
    "l1": {"Angers": "Angers SCO", "Lille": "LOSC Lille", "Lyon": "Olympique Lyonnais", "Marseille": "Olympique Marseille",
           "Paris FC": "Paris", "Paris SG": "Paris Saint Germain"},
    "liga": {"Alaves": "Deportivo Alavés", "Ath Bilbao": "Athletic Club", "Ath Madrid": "Atlético Madrid", "Barcelona": "FC Barcelona",
             "Betis": "Real Betis", "Celta": "Celta de Vigo", "Espanol": "Espanyol", "La Coruna": "Deportivo La Coruña", "Malaga": "Málaga",
             "Santander": "Racing Santander", "Sociedad": "Real Sociedad", "Vallecano": "Rayo Vallecano"},
    "sa": {"Milan": "AC Milan"},
    "bl": {"Augsburg": "FC Augsburg", "Bayern Munich": "FC Bayern München", "Dortmund": "Borussia Dortmund", "Ein Frankfurt": "Eintracht Frankfurt",
           "FC Koln": "FC Köln", "Freiburg": "SC Freiburg", "Hamburg": "Hamburger SV", "Hoffenheim": "TSG Hoffenheim",
           "Leverkusen": "Bayer 04 Leverkusen", "M'gladbach": "Borussia Mönchengladbach", "Mainz": "FSV Mainz 05",
           "Stuttgart": "VfB Stuttgart", "Union Berlin": "FC Union Berlin"},
}
def _fd_odds(r, at):
    o = [_num(r.get(c)) for c in ("AvgH", "AvgD", "AvgA")]
    if not all(x and x > 1 for x in o): return None
    od = {"at": at, "bk": "moyenne des bookmakers", "o": o, "src": "fd"}
    ou = [_num(r.get("Avg>2.5")), _num(r.get("Avg<2.5"))]
    if all(x and x > 1 for x in ou): od["ou"] = {"bk": "moyenne des bookmakers", "o": ou}
    return od

def attach_fd_big(data, at):
    """Cotes football-data pour les 5 grands championnats : remplacent le relevé manuel (raw/meta.py) quand elles sont
    au moins aussi récentes ; à date égale, le relevé manuel (meilleure cote, parfois « les deux marquent ») est gardé."""
    if not at: return
    n = 0
    for r in _rows(ROOT / "fd" / "fixtures.csv"):
        lg = FD_BIG.get(r.get("Div", "").strip())
        if not lg or lg not in data["leagues"]: continue
        L = data["leagues"][lg]; alias = FD_ALIAS.get(lg, {})
        h, a = (alias.get(x.strip(), x.strip()) for x in (r["HomeTeam"], r["AwayTeam"]))
        ids = {t["id"] for t in L["teams"]}
        if h not in ids or a not in ids:
            print(f"  ! {lg}: équipe football-data inconnue {r['HomeTeam']}-{r['AwayTeam']} (ajouter à FD_ALIAS)"); continue
        hit = [m for m in L["matches"] if m["h"] == h and m["a"] == a and "s" not in m]
        if not hit: continue                                  # déjà joué, ou pas encore dans raw/
        m = hit[0]
        if _fd_when(r)[:10] != m["d"][:10]:
            print(f"  ! {lg}: date différente pour {h}-{a} : raw {m['d']} / football-data {_fd_when(r)} (vérifier le calendrier)")
        od = _fd_odds(r, at)
        if not od: continue
        if "odds" in m and m["odds"].get("at", "") > at: continue
        if "odds" in m and m["odds"].get("at", "") == at and m["odds"].get("src") != "fd": continue
        m["odds"] = od; n += 1
    print(f"cotes football-data des 5 grands championnats : {n} match(s), relevé du {at}")

def load_fd(data, odds_at):
    root = ROOT / "fd"
    if not root.exists(): return
    fixtures = _rows(root / "fixtures.csv")
    for code, (key, name, country) in FD.items():
        cur, prev = _rows(root / f"{code}_{FD_SEASON}.csv"), _rows(root / f"{code}_{FD_PREV}.csv")
        if not cur: continue
        matches, seen = [], set()
        for r in cur:
            if r.get("FTHG", "") == "" or r.get("FTAG", "") == "": continue
            m = {"d": _fd_when(r), "h": r["HomeTeam"].strip(), "a": r["AwayTeam"].strip(), "s": [int(float(r["FTHG"])), int(float(r["FTAG"]))]}
            if r.get("HTHG", "") != "" and r.get("HTAG", "") != "": m["ht"] = [int(float(r["HTHG"])), int(float(r["HTAG"]))]
            matches.append(m); seen.add((m["h"], m["a"]))
        for r in fixtures:
            if r.get("Div", "").strip() != code: continue
            h, a = r["HomeTeam"].strip(), r["AwayTeam"].strip()
            if (h, a) in seen: continue           # déjà joué et dans les résultats
            m = {"d": _fd_when(r), "h": h, "a": a}
            od = _fd_odds(r, odds_at)
            if od: m["odds"] = od
            matches.append(m); seen.add((h, a))
        matches.sort(key=lambda m: m["d"])
        names = sorted({m["h"] for m in matches} | {m["a"] for m in matches})
        tot = {}
        for r in prev:
            if r.get("FTHG", "") == "": continue
            for t, f, a in ((r["HomeTeam"].strip(), r["FTHG"], r["FTAG"]), (r["AwayTeam"].strip(), r["FTAG"], r["FTHG"])):
                x = tot.setdefault(t, [0, 0, 0]); x[0] += 1; x[1] += int(float(f)); x[2] += int(float(a))
        pg, pgf = sum(v[0] for v in tot.values()), sum(v[1] for v in tot.values())
        data["leagues"][key] = {"name": name, "country": country, "xgAsOf": None, "source": "fd",
            "priorMu": round(pgf / pg, 4) if pg else 1.3,
            "teams": [{"id": n, "name": n, "xg": {"p": 0, "f": 0, "a": 0},
                       "prior": ({"p": tot[n][0], "f": tot[n][1], "a": tot[n][2]} if n in tot else None)} for n in names],
            "matches": matches}
    data["sources"] = data["sources"] + [["football-data.co.uk (autres championnats, et cotes moyennes des 5 grands championnats quand elles sont plus récentes)", "https://www.football-data.co.uk/data.php"]]

# ---------- Corners, cartons, tirs et tirs cadrés (football-data.co.uk) ----------
# Chaque match joué reçoit x = [corners dom., corners ext., cartons dom., cartons ext., tirs dom., tirs ext., cadrés dom., cadrés ext.]
# (cartons = jaunes + rouges). La saison précédente donne les moyennes du championnat et un coefficient « pour / contre » par
# équipe ; l'application fait le reste (statModel). Paramètres testés sur 7 saisons : backtest/bt_stats.py → stats_params.json.
STAT_COLS = [("HC", "AC"), (("HY", "HR"), ("AY", "AR")), ("HS", "AS"), ("HST", "AST")]
STAT_KEYS = ["c", "k", "s", "t"]
def _stat_row(r):
    out = []
    for h, a in STAT_COLS:
        def v(c):
            if isinstance(c, tuple):
                xs = [_num(r.get(x)) for x in c]
                return None if any(x is None for x in xs) else int(sum(xs))
            x = _num(r.get(c)); return None if x is None else int(x)
        out += [v(h), v(a)]
    return out
def _stat_prior(rows, alias):
    """Moyennes du championnat (domicile, extérieur) et coefficients pour/contre de chaque équipe sur une saison complète."""
    xs = [(alias.get(r["HomeTeam"].strip(), r["HomeTeam"].strip()), alias.get(r["AwayTeam"].strip(), r["AwayTeam"].strip()), _stat_row(r)) for r in rows]
    mu, teams = {}, {}
    for j, k in enumerate(STAT_KEYS):
        ok = [(h, a, x[2*j], x[2*j+1]) for h, a, x in xs if x[2*j] is not None and x[2*j+1] is not None]
        if len(ok) < 50: continue
        mh, ma = sum(o[2] for o in ok) / len(ok), sum(o[3] for o in ok) / len(ok)
        if mh <= 0 or ma <= 0: continue
        mu[k] = [round(mh, 3), round(ma, 3)]
        T = {}
        for h, a, xh, xa in ok:
            th = T.setdefault(h, [0, 0, 0, 0]); ta = T.setdefault(a, [0, 0, 0, 0])
            th[0] += xh; th[1] += mh; th[2] += xa; th[3] += ma
            ta[0] += xa; ta[1] += ma; ta[2] += xh; ta[3] += mh
        for t, v in T.items():
            teams.setdefault(t, {})[k] = [round(v[0] / v[1], 3), round(v[2] / v[3], 3)]
    return mu, teams

def attach_stats(data):
    pf = ROOT / "backtest" / "stats_params.json"
    if not pf.exists(): return
    P = json.loads(pf.read_text(encoding="utf-8"))
    data["statModel"] = {"params": P["params"], "test": P["test"], "fit": P["seasonsFit"], "testSeasons": P["seasonsTest"]}
    codes = {v: k for k, v in FD_BIG.items()}; codes.update({v[0]: k for k, v in FD.items()})
    n_all = 0
    for lg, code in codes.items():
        L = data["leagues"].get(lg)
        if not L: continue
        alias = FD_ALIAS.get(lg, {})
        cur, prev = _rows(ROOT / "fd" / f"{code}_{FD_SEASON}.csv"), _rows(ROOT / "fd" / f"{code}_{FD_PREV}.csv")
        ids = {t["id"] for t in L["teams"]}
        byp = {(m["h"], m["a"]): m for m in L["matches"] if "s" in m}
        n = 0
        for r in cur:
            if r.get("FTHG", "") == "": continue
            h, a = (alias.get(x.strip(), x.strip()) for x in (r["HomeTeam"], r["AwayTeam"]))
            m = byp.get((h, a))
            if not m:
                if h not in ids or a not in ids: print(f"  ! {lg}: statistiques, équipe football-data inconnue {r['HomeTeam']}-{r['AwayTeam']} (FD_ALIAS)")
                continue
            x = _stat_row(r)
            if any(v is not None for v in x): m["x"] = x; n += 1
        mu, tp = _stat_prior(prev, alias)
        if mu: L["statPrev"] = mu
        for t in L["teams"]:
            if t["id"] in tp: t["sp"] = tp[t["id"]]
        n_all += n
    print(f"statistiques de match (corners, cartons, tirs) : {n_all} matchs")

def load_cups(data, odds_at):
    """Coupes nationales : seuls les matchs entre deux équipes suivies (même pays) sont gardés ; la force de chaque
    équipe vient de son championnat, corrigée de l'écart entre divisions (calculé dans l'application, voir bt_cups.py)."""
    for key, (name, country, lgs) in cups.CUPS.items():
        f = ROOT / "raw" / f"cup_{key}.txt"
        if not f.exists(): continue
        owner = {}
        for lg in lgs:
            for t in data["leagues"].get(lg, {}).get("teams", []):
                if t["id"] in owner: sys.exit(f"{key}: nom d'équipe ambigu {t['id']} ({owner[t['id']]} et {lg})")
                owner[t["id"]] = (lg, t["name"])
        matches = []
        for m in parse(f"cup_{key}"):
            miss = [x for x in (m["h"], m["a"]) if x not in owner]
            if miss:
                print(f"  ! {key}: match ignoré (équipe non suivie ou nom inexact) {m['h']}-{m['a']} : {miss}"); continue
            matches.append(m)
        if not matches: continue                 # pas de match à afficher : la coupe n'apparaît pas dans l'application
        attach_odds(key, matches, cups.ODDS.get(key, {}), getattr(cups, "ODDS_AT", odds_at))
        attach_context(key, matches)            # contexte vérifié aussi en coupe : c'est là que la rotation est la plus fréquente
        ids = sorted({m["h"] for m in matches} | {m["a"] for m in matches}, key=lambda i: (lgs.index(owner[i][0]), i))
        data["leagues"][key] = {"name": name, "country": country, "type": "cup", "leagues": lgs,
            "teams": [{"id": i, "name": owner[i][1], "lg": owner[i][0]} for i in ids], "matches": matches}
    data["sources"] = data["sources"] + cups.SOURCES

def load_espn(data):
    """Compétitions féminines (ESPN, voir fetch_espn.py) : championnats comme les « autres championnats » (buts seulement,
    saison précédente comme point de départ) ; coupes d'Europe féminines ajustées à part des coupes masculines."""
    from zoneinfo import ZoneInfo
    from fetch_espn import WOMEN
    root = ROOT / "espn"
    if not root.exists(): return
    paris, utc = ZoneInfo("Europe/Paris"), dt.timezone.utc
    def when(u):
        return dt.datetime.strptime(u[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=utc).astimezone(paris).strftime("%Y-%m-%dT%H:%M")
    SEASON = "2026-07-01"
    loaded = {}
    for key, (code, name, country) in WOMEN.items():
        f = root / f"{key}.json"
        if not f.exists(): continue
        rows = json.loads(f.read_text(encoding="utf-8"))
        cur = [r for r in rows if when(r["utc"]) >= SEASON]
        prev = [r for r in rows if when(r["utc"]) < SEASON and "s" in r]
        matches = []
        for r in cur:
            m = {"d": when(r["utc"]), "h": r["h"], "a": r["a"]}
            if "s" in r: m["s"] = r["s"]
            elif r["st"] != "STATUS_SCHEDULED": continue      # en cours ou statut inconnu : l'application suit les matchs à venir
            if "ht" in r: m["ht"] = r["ht"]
            matches.append(m)
        if not matches: continue
        matches.sort(key=lambda m: m["d"])
        loaded[key] = (name, country, matches, prev)
    dom_ids = {k: {t for m in v[2] for t in (m["h"], m["a"])} for k, v in loaded.items() if v[1]}
    for key, (name, country, matches, prev) in loaded.items():
        names = sorted({m["h"] for m in matches} | {m["a"] for m in matches})
        if country:
            tot = {}
            for r in prev:
                for t, gf, ga in ((r["h"], r["s"][0], r["s"][1]), (r["a"], r["s"][1], r["s"][0])):
                    x = tot.setdefault(t, [0, 0, 0]); x[0] += 1; x[1] += gf; x[2] += ga
            pg, pgf = sum(v[0] for v in tot.values()), sum(v[1] for v in tot.values())
            data["leagues"][key] = {"name": name, "country": country, "w": True, "xgAsOf": None, "source": "espn",
                "priorMu": round(pgf / pg, 4) if pg else 1.35,
                "teams": [{"id": n, "name": n, "xg": {"p": 0, "f": 0, "a": 0},
                           "prior": ({"p": tot[n][0], "f": tot[n][1], "a": tot[n][2]} if n in tot else None)} for n in names],
                "matches": matches}
        else:
            def dom(n):
                for k, ids in dom_ids.items():
                    if n in ids: return {"lg": k, "id": n}
                return None
            teams = []
            for n in names:
                d = dom(n)
                teams.append({"id": n, "name": n, "country": loaded[d["lg"]][1] if d else None, "dom": d})
            data["leagues"][key] = {"name": name, "type": "euro", "w": True, "coefAsOf": None, "teams": teams, "matches": matches}
    if loaded:
        data["sources"] = data["sources"] + [["ESPN (compétitions féminines : résultats et calendrier)", "https://www.espn.com/soccer/competitions"]]

def build(generated_at, odds_at):
    data = {"generatedAt": generated_at, "version": 2, "sources": meta.SOURCES, "leagues": {}, "contextAt": context.CHECKED_AT,
            "oddsManualAt": odds_at}   # date du relevé manuel (raw/meta.py, raw/euro.py), reprise telle quelle par --auto
    xg_auto_f = ROOT / "raw" / "xg_auto.json"      # xG lus automatiquement sur statz.ai (fetch_statz.py)
    xg_auto = json.loads(xg_auto_f.read_text(encoding="utf-8")) if xg_auto_f.exists() else {}
    for lg, L in meta.LEAGUES.items():
        matches = parse(lg)
        names = sorted({m["h"] for m in matches} | {m["a"] for m in matches})
        A = xg_auto.get(lg)
        if A and all(n in A["teams"] for n in names):   # relevé automatique (toujours plus récent que le relevé manuel)
            y, mo, dd = A["asOf"].split("-")
            mois = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."][int(mo) - 1]
            L = dict(L, xg={n: tuple(v) for n, v in A["teams"].items()}, xgAsOf=f"{int(dd)} {mois} {y}")
        elif A:
            print(f"  ! {lg}: xG automatiques ignorés (équipes manquantes : {[n for n in names if n not in A['teams']]})")
        missing = [n for n in names if n not in L["xg"] or n not in L["prior"]]
        if missing:
            sys.exit(f"{lg}: équipes sans xG ou prior: {missing}")
        attach_odds(lg, matches, L["odds"], odds_at)
        attach_context(lg, matches)
        pg, pgf = L["priorTotals"]
        teams = []
        for n in names:
            xp, xf, xa = L["xg"][n]
            pr = L["prior"][n]
            teams.append({"id": n, "name": L["display"].get(n, n),
                          "xg": {"p": xp, "f": xf, "a": xa},
                          "prior": None if pr is None else {"p": pr[0], "f": pr[1], "a": pr[2]}})
        data["leagues"][lg] = {"name": L["name"], "country": L["country"], "xgAsOf": L["xgAsOf"],
                               "priorMu": round(pgf / pg, 4), "teams": teams, "matches": matches}
    # Coupes d'Europe : modèle Elo-like ajusté dans l'application (pays, niveau domestique, coupe, résultats européens)
    data["uefaCountry"] = euro.COUNTRY_COEF
    data["sources"] = meta.SOURCES + euro.SOURCES
    for lg, clubs in euro.CLUBS.items():
        matches = parse(lg)
        names = sorted({m["h"] for m in matches} | {m["a"] for m in matches})
        missing = [n for n in names if n not in clubs]
        if missing:
            sys.exit(f"{lg}: clubs inconnus {missing}")
        for n, (disp, ctry, dom) in clubs.items():
            if ctry not in euro.COUNTRY_COEF: sys.exit(f"{lg}: pays sans coefficient {ctry}")
            if dom and dom[1] not in {t["id"] for t in data["leagues"][dom[0]]["teams"]}:
                sys.exit(f"{lg}: lien domestique introuvable {n} -> {dom}")
        attach_odds(lg, matches, getattr(euro, "ODDS", {}).get(lg, {}), odds_at)
        attach_context(lg, matches)
        data["leagues"][lg] = {"name": euro.NAMES[lg], "type": "euro", "coefAsOf": euro.COEF_AS_OF,
            "teams": [{"id": n, "name": d, "country": c, "dom": ({"lg": dm[0], "id": dm[1]} if dm else None)} for n, (d, c, dm) in clubs.items()],
            "matches": matches}
    fx_at = fixtures_at(generated_at)
    attach_fd_big(data, fx_at)
    load_fd(data, fx_at or generated_at[:10])
    load_cups(data, odds_at)
    load_espn(data)
    attach_stats(data)
    feed = ROOT / "raw" / "odds_feed.json"      # relevé commun The Odds API (fetch_odds.py) ; l'application ignore les cotes de plus de 48 h
    if feed.exists(): data["oddsFeed"] = json.loads(feed.read_text(encoding="utf-8"))
    return data

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        # reconstruction automatique (tâche GitHub) : heure de Paris maintenant, date des cotes des 5 championnats inchangée
        from zoneinfo import ZoneInfo
        gen = dt.datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%dT%H:%M")
        prev = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
        ats = [m["odds"]["at"] for k, L in prev["leagues"].items() if L.get("source") != "fd" for m in L["matches"] if "odds" in m and m["odds"].get("src") != "fd"]
        odds_at = prev.get("oddsManualAt") or (max(ats) if ats else gen[:10])
    else:
        gen = sys.argv[1] if len(sys.argv) > 1 else dt.datetime.now().strftime("%Y-%m-%dT%H:%M")
        odds_at = sys.argv[2] if len(sys.argv) > 2 else gen[:10]
    data = build(gen, odds_at)
    (ROOT / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for lg, L in data["leagues"].items():
        played = [m for m in L["matches"] if "s" in m]
        print(lg, len(L["teams"]), "équipes,", len(played), "joués,", len(L["matches"]) - len(played), "à venir,",
              sum(1 for m in L["matches"] if "odds" in m), "cotes")
