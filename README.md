# Poweranalyse: Markenerweiterung oder Neumarke

Simulationsbasierte Poweranalyse für ein Wahlexperiment im Rahmen einer Masterarbeit (M.A. in Marketing Management, Universität St. Gallen). Das Repository bestimmt die Stichprobengrösse für eine Online-Erhebung über Prolific, in der Konsument:innen bei variierendem Fit zwischen einem Produkt unter einer bestehenden Marke und einem Produkt unter einer Neumarke wählen.

## Fragestellung der Poweranalyse

Die Analyse prüft zwei Ziele.

1. **Nachweis des Fit-Effekts.** Sinkt der Anteil der Wahlen für die Markenerweiterung mit abnehmendem Fit?
2. **Präzision des Kipppunkts.** Lässt sich der Fit, ab dem die Neumarke häufiger gewählt wird als die Markenerweiterung, auf etwa eine Fit-Stufe genau bestimmen? Das 95-%-Konfidenzintervall soll dafür nicht breiter sein als der Abstand zweier Fit-Stufen.

## Ergebnis

Bei fünf Fit-Stufen und einem mittleren Effekt (Wahlanteil der Erweiterung 70 % bei hohem, 30 % bei tiefem Fit) gilt:

| N | Teststärke | Breite des 95-%-KI des Kipppunkts |
|---|---|---|
| 50 | .997 | .408 |
| 100 | 1.000 | .292 |
| **150** | **1.000** | **.236** |
| 300 | 1.000 | .165 |

Ab **N = 150** liegt die Breite des Konfidenzintervalls unter dem Stufenabstand von .25. Bei einem kleinen Effekt (60 % → 40 %) beträgt die Teststärke mit 150 Personen .98. Im Nullszenario ohne Fit-Effekt entspricht die Fehlerrate erster Art dem nominellen Niveau (.0098, .0509 und .1020 bei α = .01, .05 und .10).

![Teststärke und Präzision des Kipppunkts](results/power_analyse_abbildung.png)

## Modell

Die Wahl von Person *i* in Fit-Stufe *j* folgt einem logistischen Modell mit personenspezifischem Achsenabschnitt.

```
logit P(Y_ij = 1) = β0 + β1 · Fit_j + u_i,    u_i ~ N(0, σ²)
```

`Y = 1` bedeutet die Wahl des Produkts unter der bestehenden Marke, der Fit ist von 0 (tief) bis 1 (hoch) skaliert. Der Kipppunkt ist `−β0 / β1`. Die Effektgrössen sind als Wahlanteile auf Populationsebene festgelegt und mit der Näherung von Zeger et al. (1988) in personenbezogene Koeffizienten umgerechnet.

Jeder simulierte Datensatz wird mit einer logistischen Regression und nach Personen geclusterten Standardfehlern ausgewertet (Wald-Test für den Fit-Koeffizienten). Der Standardfehler des Kipppunkts folgt aus der Delta-Methode.

| Parameter | Wert |
|---|---|
| Fit-Stufen | 5, gleichmässig verteilt |
| Wahlen pro Person | 1 pro Stufe |
| Effektgrössen | klein 60 → 40 %, mittel 70 → 30 % (Referenz), gross 80 → 20 % |
| Streuung zwischen Personen (SD, Logit-Skala) | 1.0, Sensitivität 0.5 und 2.0 |
| Signifikanzniveau | α = .05, zweiseitig |
| Stichprobengrössen | 50, 75, 100, 150, 200, 300 |
| Simulationen | 1'000 pro Szenario, 10'000 im Nullszenario |
| Startwerte | 20261225 (Hauptsimulation), 1225 (Nullszenario) |

## Reproduzieren

```bash
pip install -r requirements.txt
python src/simulation.py   # etwa 1 Minute, schreibt die CSV-Dateien in results/
python src/abbildung.py    # erzeugt results/power_analyse_abbildung.png
```

Ohne lokale Python-Installation lässt sich `src/simulation.py` auch in Google Colab ausführen.

## Inhalt

```
.
├── README.md
├── requirements.txt
├── src/
│   ├── simulation.py          Simulation, Sensitivitätsanalyse und Validierung
│   └── abbildung.py           Abbildung aus den Ergebnissen
├── results/
│   ├── power_analyse_5_stufen.csv       Teststärke und KI-Breite je Szenario
│   ├── validierung_nullszenario.csv     Fehler erster Art im Nullszenario
│   └── power_analyse_abbildung.png
└── docs/
    └── Poweranalyse_Konsumentenerhebung.docx   ausführliche Dokumentation
```

## Annahmen und Grenzen

- Die Streuung zwischen Personen und der mittlere Effekt als Referenz sind Setzungen und werden mit den Daten des Pretests überprüft.
- Die Simulation nimmt gleichmässig verteilte Fit-Stufen und einen Kipppunkt in der Mitte der Skala an. In der Hauptstudie wird der wahrgenommene Fit gemessen.
- Jede Person trifft eine Wahl pro Fit-Stufe. Mehrere Wahlen pro Stufe würden die Präzision erhöhen.
- Die Werte unterliegen einem Simulationsfehler von höchstens rund ±.03.

## Literatur

- Arnold, B. F., Hogan, D. R., Colford, J. M., & Hubbard, A. E. (2011). Simulation methods to estimate design power: An overview for applied research. *BMC Medical Research Methodology, 11*, 94. https://doi.org/10.1186/1471-2288-11-94
- Cohen, J. (1992). Statistical power analysis. *Current Directions in Psychological Science, 1*(3), 98–101. https://doi.org/10.1111/1467-8721.ep10768783
- Stoner, J. L., Felix, R., & Stadler Blank, A. (2023). Best practices for implementing experimental research methods. *International Journal of Consumer Studies, 47*(4), 1579–1595. https://doi.org/10.1111/ijcs.12878
- Zeger, S. L., Liang, K.-Y., & Albert, P. S. (1988). Models for longitudinal data: A generalized estimating equation approach. *Biometrics, 44*(4), 1049–1060. https://doi.org/10.2307/2531734
