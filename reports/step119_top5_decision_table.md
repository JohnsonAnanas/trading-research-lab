# Step 119 — Top-5 Decision Table

> ⚠️ Une hypothèse ne passe que si : **PIT strict OK · occurrence suffisante · mécanisme distinct ·
> non-tautologique · pas entièrement proxy du VIX/SPY.** Aucun PnL.

| hyp | catégorie | falsification | **tier** | raison |
|---|---|---|---|---|
| **H13** | credit_stress_proxy | PASS | **WATCH** | voit les stress (OAS absent) ✓ mais distinction vs VIX non testée + 3 épisodes seulement |
| **H11** | breadth_rotation | KILL | **KILL** | réfutée : dispersion plus basse aux transitions (0.0586 < 0.0628) |
| **H04** | regime_persistence | KILL | **KILL** | réfutée : no_clear (run 3) plus persistant que growth (2) |
| **H09** | breadth_rotation | PASS | **PIT_READY** | distinct (120 j / 7.4 %, multi-label), breadth-based (≠ VIX/SPY) |
| **H07** | cross_asset_confirmation | PASS | **PIT_READY** | la confirmation énergie ajoute du signal inflation (0.49 vs 0.33) |

`step119_top5_decision_table.csv`.

## Détail des gates

- **PIT strict OK** : tous (panel strict, 0 leakage). ✓
- **Occurrence suffisante** : H09 ✓ (120 j) · H07 ✓ (jours commodity+) · H13 **faible** (3 épisodes).
- **Mécanisme distinct** : H09 ✓ (breadth) · H07 ✓ (filtre confirmation) · H13 ⚠️ (vs VIX à prouver).
- **Non-tautologique** : H09/H07/H13 ✓.
- **Pas un proxy VIX/SPY** : H09 ✓ · H07 ✓ · H13 ⚠️ (drawdown crédit corrèle au VIX en stress).

## Conclusion

- **2 morts** (H11, H04) — réfutées par la structure, ne seront pas testées.
- **1 en attente** (H13) — survit mais doit prouver sa distinction vs VIX + plus d'épisodes.
- **2 PIT-ready** (H09, H07) — éligibles à un futur test **pré-enregistré** (pas encore une stratégie).

**Hypothèse unique recommandée** pour le premier test pré-enregistré : **H09** (la plus distincte
des proxys VIX/SPY, l'occurrence la plus large, mécanisme de crowding clair).
