"""Simulationsbasierte Poweranalyse fuer ein Wahlexperiment zu Markenerweiterung und Neumarke.

Jede Person waehlt in K Fit-Stufen je einmal zwischen einem Produkt unter einer
bestehenden Marke (Markenerweiterung) und einem Produkt unter einer Neumarke.
Ausgewertet wird mit einer logistischen Regression und nach Personen geclusterten
Standardfehlern (Wald-Test fuer den Fit-Koeffizienten).

Aufruf (aus dem Hauptordner des Repositorys):
    python src/simulation.py

Ausgabe:
    results/power_analyse_5_stufen.csv   Teststaerke und Praezision des Kipppunkts
    results/validierung_nullszenario.csv Fehler erster Art im Nullszenario
"""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.special import expit, logit

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------- Parameter
ALPHA = 0.05                      # Signifikanzniveau, zweiseitig
K = 5                             # Fit-Stufen, gleichmaessig von 0 (tief) bis 1 (hoch)
REPS = 1000                       # simulierte Datensaetze pro Szenario
REPS_NULL = 10000                 # Datensaetze im Nullszenario
N_GRID = [50, 75, 100, 150, 200, 300]
SD_GRID = [0.5, 1.0, 2.0]         # Streuung zwischen Personen (SD auf der Logit-Skala)
EFFECTS = {"klein": 0.60, "mittel": 0.70, "gross": 0.80}  # Wahlanteil Erweiterung bei hoechstem Fit
SEED_MAIN, SEED_NULL = 20261225, 1225

OUT = Path(__file__).resolve().parent.parent / "results"


def calib_conditional_slope(p_hi, sigma):
    """Marginale Steigung (Populationsebene) in personenbezogene Steigung umrechnen.

    Zielwerte: Wahlanteil p_hi bei hoechstem Fit, 1 - p_hi bei tiefstem Fit.
    Naeherung nach Zeger, Liang & Albert (1988).
    """
    b_marg = logit(p_hi) - logit(1 - p_hi)
    return b_marg * np.sqrt(1 + 0.346 * sigma**2)


def sim_once(N, k, b1c, sigma, rng):
    """Einen Datensatz erzeugen und auswerten.

    Rueckgabe: p-Wert des Fit-Koeffizienten, Steigung, Kipppunkt, Standardfehler des Kipppunkts.
    """
    fit = np.linspace(0, 1, k)
    u = rng.normal(0, sigma, N)                    # Zufallsachsenabschnitt pro Person
    b0c = -0.5 * b1c                               # Kipppunkt in der Mitte der Fit-Skala
    y = rng.binomial(1, expit(b0c + b1c * fit[None, :] + u[:, None])).ravel()
    X = sm.add_constant(np.tile(fit, N))
    grp = np.repeat(np.arange(N), k)
    try:
        r = sm.Logit(y, X).fit(disp=0, cov_type="cluster", cov_kwds={"groups": grp})
        b0, b1 = r.params
        V = r.cov_params()
        g = np.array([-1 / b1, b0 / b1**2])        # Delta-Methode fuer -b0/b1
        return r.pvalues[1], b1, -b0 / b1, np.sqrt(g @ V @ g)
    except Exception:                               # z. B. perfekte Trennung
        return (np.nan,) * 4


def wilson(p, n, z=1.96):
    """Wilson-95-%-Intervall fuer einen simulierten Anteil (Monte-Carlo-Fehler)."""
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main():
    OUT.mkdir(exist_ok=True)

    # --- Hauptsimulation inkl. Sensitivitaet gegenueber der Streuung zwischen Personen
    rng = np.random.default_rng(SEED_MAIN)
    rows = []
    for sd in SD_GRID:
        for name, p_hi in EFFECTS.items():
            bc = calib_conditional_slope(p_hi, sd)
            for N in N_GRID:
                res = np.array([sim_once(N, K, bc, sd, rng) for _ in range(REPS)])
                ok = ~np.isnan(res[:, 0])
                pw = np.mean(res[ok, 0] < ALPHA)
                lo, hi = wilson(pw, ok.sum())
                rows.append(dict(SD_Person=sd, Effekt=name, Anteil_hoch=p_hi,
                                 Anteil_tief=round(1 - p_hi, 2), N=N, Fit_Stufen=K,
                                 Power=pw, Power_KI_unten=lo, Power_KI_oben=hi,
                                 KI_Breite_Kipppunkt_Median=np.median(2 * 1.96 * res[ok, 3]),
                                 Simulationen=int(ok.sum())))
    df = pd.DataFrame(rows)
    df.round(3).to_csv(OUT / "power_analyse_5_stufen.csv", index=False)

    # --- Validierung: kein Fit-Effekt (Arnold et al., 2011)
    rng = np.random.default_rng(SEED_NULL)
    pn = np.array([sim_once(150, K, 0.0, 1.0, rng)[0] for _ in range(REPS_NULL)])
    pn = pn[~np.isnan(pn)]
    val = pd.DataFrame({"Alpha": [0.01, 0.05, 0.10]})
    val["Ablehnungsrate"] = [np.mean(pn < a) for a in val.Alpha]
    val.to_csv(OUT / "validierung_nullszenario.csv", index=False)

    # --- Zusammenfassung
    ref = df[(df.SD_Person == 1.0) & (df.Effekt == "mittel")]
    step = 1 / (K - 1)
    n_req = ref[ref.KI_Breite_Kipppunkt_Median <= step].N.min()
    print("Fehler erster Art im Nullszenario (N = 150):")
    print(val.to_string(index=False))
    print("\nReferenzszenario (mittlerer Effekt, SD 1.0):")
    print(ref[["N", "Power", "KI_Breite_Kipppunkt_Median"]].round(3).to_string(index=False))
    print(f"\nKleinste N mit KI-Breite des Kipppunkts <= Stufenabstand ({step:.2f}): {n_req}")


if __name__ == "__main__":
    main()
