# Sorties chiffrées

| Fichier | Contenu | Produit par |
|---|---|---|
| `resultats_python.json` | Ensemble des estimations, IC et diagnostics | `python/analyse_causale.py` |
| `synthese_estimateurs.csv` | Comparaison des estimateurs (naïf, g-computation, IPW) | `R/audit_incendie_causal.R` |
| `profils_par_groupe.csv` | Caractéristiques moyennes par groupe de traitement | `R/audit_incendie_causal.R` |
| `odds_ratios.csv` | Odds Ratios avec intervalles de confiance | `R/audit_incendie_causal.R` |

Les fichiers CSV sont régénérés à chaque exécution du script R ; le JSON à chaque exécution du script Python.
