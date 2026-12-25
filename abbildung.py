"""Abbildung zur Poweranalyse aus results/power_analyse_5_stufen.csv erzeugen.

Aufruf (aus dem Hauptordner des Repositorys, nach src/simulation.py):
    python src/abbildung.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RES = Path(__file__).resolve().parent.parent / "results"

d = pd.read_csv(RES / "power_analyse_5_stufen.csv")
m = d[d.SD_Person == 1.0]
series = [("klein", "klein (60 % → 40 %)", "#8C8C8C", "o", 1.0),
          ("mittel", "mittel (70 % → 30 %)", "#1F5FA8", "s", 1.4),
          ("gross", "gross (80 % → 20 %)", "#4D4D4D", "^", 1.0)]

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.7), layout="constrained")
for key, label, color, marker, lw in series:
    s = m[m.Effekt == key].sort_values("N")
    axs[0].errorbar(s.N, s.Power, yerr=[s.Power - s.Power_KI_unten, s.Power_KI_oben - s.Power],
                    color=color, marker=marker, ms=4, lw=lw, capsize=2, label=label)
    ss = s.dropna(subset=["KI_Breite_Kipppunkt_Median"])
    axs[1].plot(ss.N, ss.KI_Breite_Kipppunkt_Median, color=color, marker=marker, ms=4, lw=lw)

axs[0].axhline(0.80, color="#6B6B6B", lw=0.8, ls="--", zorder=0)
axs[0].text(305, 0.785, ".80", color="#6B6B6B", fontsize=7, va="top", ha="right")
axs[1].axhline(0.25, color="#6B6B6B", lw=0.8, ls="--", zorder=0)
axs[1].text(305, 0.265, "Abstand zweier Fit-Stufen", color="#6B6B6B", fontsize=7, va="bottom", ha="right")
axs[0].set(xlabel="Stichprobengrösse N", ylabel="Teststärke", ylim=(0.55, 1.03), title="Nachweis des Fit-Effekts")
axs[1].set(xlabel="Stichprobengrösse N", ylabel="Breite des 95-%-KI\n(Anteil der Fit-Skala)",
           ylim=(0, 0.78), title="Genauigkeit des Kipppunkts")
for ax, letter in zip(axs, "ab"):
    ax.set_xticks([50, 100, 150, 200, 300])
    ax.margins(x=0.04)
    ax.set_title(letter, loc="left", fontweight="bold", x=-0.18)
fig.legend(loc="outside lower center", ncols=3, fontsize=8,
           title="Effektgrösse (Wahlanteil der Erweiterung bei hohem → tiefem Fit)", title_fontsize=7, frameon=False)
fig.savefig(RES / "power_analyse_abbildung.png", dpi=400, bbox_inches="tight")
print("Gespeichert:", RES / "power_analyse_abbildung.png")
