"""Corners, cartons, tirs et tirs cadrés : modèle testé chronologiquement (7 saisons, 12 championnats football-data).

Modèle (identique à l'application, app.html, fonction statModel) pour une statistique X (corners, cartons…) :
  - moyennes du championnat à domicile et à l'extérieur (saison en cours, complétée par la saison précédente : W0 matchs fictifs) ;
  - pour chaque équipe, un coefficient « pour » (X obtenus / X attendus d'une équipe moyenne au même endroit) et « contre »,
    complétés par K matchs fictifs au niveau de la saison précédente ramené vers 1 (B), ou de 1 pour un promu ;
  - attendu à domicile = moyenne domicile × pour(dom.) × contre(ext.) ; à l'extérieur, l'inverse ;
  - loi binomiale négative (variance = m + m²/R) pour le total du match et pour chaque équipe.
Paramètres choisis sur 2020-21 à 2022-23, testés sur 2023-24 à 2025-26 (hors échantillon) ; écrits dans stats_params.json.

  cd backtest && python3 bt_stats.py
"""
import json, os, itertools
import numpy as np, pandas as pd
from scipy.stats import nbinom

LGS = ["E0", "SP1", "I1", "D1", "F1", "E1", "E2", "E3", "SP2", "I2", "D2", "F2"]
SEAS = ["1920", "2021", "2122", "2223", "2324", "2425", "2526"]
FIT, TEST = ["2021", "2122", "2223"], ["2324", "2425", "2526"]
STATS = {"c": ("HC", "AC"), "k": (("HY", "HR"), ("AY", "AR")), "s": ("HS", "AS"), "t": ("HST", "AST")}
LINES = {"c": [7.5, 8.5, 9.5, 10.5, 11.5], "k": [2.5, 3.5, 4.5, 5.5], "s": [20.5, 22.5, 24.5, 26.5], "t": [6.5, 7.5, 8.5, 9.5]}
TLINES = {"c": [3.5, 4.5, 5.5], "k": [0.5, 1.5, 2.5], "s": [9.5, 11.5, 13.5], "t": [2.5, 3.5, 4.5]}
W0 = 50

def col(d, c):
    if isinstance(c, tuple): return sum(pd.to_numeric(d[x], errors="coerce") for x in c)
    return pd.to_numeric(d[c], errors="coerce")

def load():
    out = []
    for l in LGS:
        for s in SEAS:
            f = f"data/{l}_{s}.csv"
            if not os.path.exists(f): continue
            d = pd.read_csv(f, encoding="utf-8-sig", on_bad_lines="skip").dropna(subset=["HomeTeam", "AwayTeam"])
            d["lg"], d["season"] = l, s
            d["date"] = pd.to_datetime(d["Date"], dayfirst=True, errors="coerce")
            for k, (h, a) in STATS.items():
                if all(x in d.columns for x in (h if isinstance(h, tuple) else (h,))) and all(x in d.columns for x in (a if isinstance(a, tuple) else (a,))):
                    d[k + "h"], d[k + "a"] = col(d, h), col(d, a)
                else:
                    d[k + "h"], d[k + "a"] = np.nan, np.nan
            out.append(d[["lg", "season", "date", "HomeTeam", "AwayTeam"] + [k + x for k in STATS for x in "ha"]])
    return pd.concat(out, ignore_index=True).sort_values(["lg", "date"]).reset_index(drop=True)

def predict(D, st, K, B):
    """Attendus (domicile, extérieur) de la statistique st pour chaque match, calculés avant le match."""
    lam = np.full((len(D), 2), np.nan)
    for lg, G in D.groupby("lg", sort=False):
        prev_r, prev_mu = {}, None
        for s in SEAS:
            S = G[G.season == s]
            if not len(S): continue
            sh, sa = 0.0, 0.0; n = 0
            T = {}   # équipe -> [X pour, attendu pour, X contre, attendu contre]
            for idx, day in S.groupby("date", sort=True):
                mu = ((sh + W0 * prev_mu[0]) / (n + W0), (sa + W0 * prev_mu[1]) / (n + W0)) if prev_mu else ((sh / n, sa / n) if n >= 20 else None)
                if mu:
                    mbar = (mu[0] + mu[1]) / 2
                    def coef(t):
                        p = prev_r.get(t, (1.0, 1.0)); p = (1 + B * (p[0] - 1), 1 + B * (p[1] - 1))
                        x = T.get(t, [0, 0, 0, 0])
                        return ((x[0] + K * mbar * p[0]) / (x[1] + K * mbar), (x[2] + K * mbar * p[1]) / (x[3] + K * mbar))
                    for i, r in day.iterrows():
                        ah, dh = coef(r.HomeTeam); aa, da = coef(r.AwayTeam)
                        lam[i] = (mu[0] * ah * da, mu[1] * aa * dh)
                # mise à jour après la journée
                for i, r in day.iterrows():
                    xh, xa = r[st + "h"], r[st + "a"]
                    if np.isnan(xh) or np.isnan(xa): continue
                    # sans saison précédente (1re saison du fichier, jamais évaluée) : moyennes de toute la saison
                    mu_u = mu or (np.nanmean(S[st + "h"]), np.nanmean(S[st + "a"]))
                    th = T.setdefault(r.HomeTeam, [0, 0, 0, 0]); ta = T.setdefault(r.AwayTeam, [0, 0, 0, 0])
                    th[0] += xh; th[1] += mu_u[0]; th[2] += xa; th[3] += mu_u[1]
                    ta[0] += xa; ta[1] += mu_u[1]; ta[2] += xh; ta[3] += mu_u[0]
                    sh += xh; sa += xa; n += 1
            if n:
                prev_mu = (sh / n, sa / n)
                prev_r = {t: (x[0] / x[1] if x[1] else 1.0, x[2] / x[3] if x[3] else 1.0) for t, x in T.items()}
    return lam

def nb_over(line, m, R):
    m = np.maximum(m, 1e-6); return 1 - nbinom.cdf(np.floor(line), R, R / (R + m))

def nb_ll(x, m, R):
    m = np.maximum(m, 1e-6); return nbinom.logpmf(x, R, R / (R + m))

def fit_R(x, m):
    best = None
    for R in [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 100, 200, 1000]:
        ll = nb_ll(x, m, R).sum()
        if best is None or ll > best[1]: best = (R, ll)
    return best[0]

def main():
    D = load()
    params, report = {"W0": W0, "lines": LINES, "teamLines": TLINES}, {}
    for st in STATS:
        ok = D[st + "h"].notna() & D[st + "a"].notna()
        best = None
        for K, B in itertools.product([8, 16, 24, 32, 48], [0.2, 0.4, 0.6]):
            lam = predict(D, st, K, B)
            sel = ok & D.season.isin(FIT) & ~np.isnan(lam[:, 0])
            x = (D[st + "h"] + D[st + "a"])[sel].values; m = lam[sel].sum(1)
            R = fit_R(x, m); ll = nb_ll(x, m, R).mean()
            if best is None or ll > best[0]: best = (ll, K, B, R)
        _, K, B, R = best
        lam = predict(D, st, K, B)
        selF = ok & D.season.isin(FIT) & ~np.isnan(lam[:, 0])
        Rt = fit_R(np.r_[D[st + "h"][selF].values, D[st + "a"][selF].values], np.r_[lam[selF, 0], lam[selF, 1]])
        sel = ok & D.season.isin(TEST) & ~np.isnan(lam[:, 0])
        x = (D[st + "h"] + D[st + "a"])[sel].values; m = lam[sel].sum(1)
        # référence naïve : moyenne du championnat seulement (mêmes moyennes, coefficients d'équipe à 1)
        base = predict(D, st, 1e9, 0.0)[sel].sum(1)
        Rb = fit_R(x, base)
        rows = []
        for L in LINES[st]:
            p, pb, y = nb_over(L, m, R), nb_over(L, base, Rb), (x > L).astype(float)
            rows.append({"line": L, "n": int(len(y)), "annonce": round(p.mean() * 100, 1), "observe": round(y.mean() * 100, 1),
                         "brier": round(((p - y) ** 2).mean(), 4), "brierRef": round(((pb - y) ** 2).mean(), 4)})
        # calibration par tranche (toutes lignes confondues)
        P = np.concatenate([nb_over(L, m, R) for L in LINES[st]]); Y = np.concatenate([(x > L).astype(float) for L in LINES[st]])
        cal = []
        for lo in np.arange(0, 1, 0.1):
            s = (P >= lo) & (P < lo + 0.1)
            if s.sum() >= 30: cal.append([round(lo * 100), round(P[s].mean() * 100, 1), round(Y[s].mean() * 100, 1), int(s.sum())])
        mae, maeb = np.abs(x - m).mean(), np.abs(x - base).mean()
        params[st] = {"K": K, "B": B, "R": R, "Rteam": Rt}
        report[st] = {"n": int(sel.sum()), "mae": round(mae, 3), "maeRef": round(maeb, 3), "lines": rows, "cal": cal,
                      "meanPred": round(m.mean(), 2), "meanObs": round(x.mean(), 2)}
        print(f"\n== {st} : K={K} B={B} R={R} Rteam={Rt} · test {sel.sum()} matchs · écart moyen {mae:.2f} (réf. {maeb:.2f}) · attendu {m.mean():.2f} observé {x.mean():.2f}")
        for r in rows: print("  plus de", r["line"], ":", r["annonce"], "% annoncé,", r["observe"], "% observé · Brier", r["brier"], "réf.", r["brierRef"])
        for c in cal: print("  tranche", c)
    json.dump({"params": params, "test": report, "seasonsFit": FIT, "seasonsTest": TEST, "leagues": LGS},
              open("stats_params.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
