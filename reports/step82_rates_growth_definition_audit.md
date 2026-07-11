# Step 82 — Rates / Growth Definition Audit (No Optimization)

> ⚠️ **Diagnostic par cohérence économique + distribution des features + événements pré-déclarés.
> AUCUNE calibration sur performance, AUCUN PnL, AUCUNE recherche du « meilleur seuil ».**

_Pourquoi `rates_stress` est sous-détecté et `growth_risk_on` peut être trop strict._
Distribution complète : `step82_feature_distribution_diagnostics.csv`.

## Distribution des features clés (2020-2026)

| feature | p10 | p50 | p90 | max |
|---|---|---|---|---|
| dgs10_change_20d (pp) | — | 0.03 | 0.37 | 0.85 |
| vix_level | — | 18.96 | 29.49 | 82.69 |
| hy_oas_level (bps) | — | 314 | 397 | **461** |
| yield_curve_10y_2y (pp) | — | 0.36 | 1.08 | 1.59 |

## rates_stress sous-détecté

- Signature : `dgs10_change_20d > 0.5` (pp sur ~20 j). Or **seulement 4.2 %** des jours dépassent
  0.5 pp (p90 = 0.37, max = 0.85). Le seuil est ≈ **p96** de la distribution.
- 2022 a vu des hausses **graduelles mais persistantes** (beaucoup de fenêtres 20 j à +0.3/0.4 pp)
  qui ne franchissent jamais 0.5 → 2022 tombe en sideways.
- **Constat économique (pas un réglage)** : un régime « rates_stress » devrait aussi capter une
  **dérive soutenue** (ex. niveau DGS10 élevé + changement positif persistant), pas seulement un
  saut de 20 j. Proposition de **définition** (à valider, non optimisée) : `dgs10_change_20d` au
  ~p85 **OU** (DGS10 en forte hausse sur 60-126 j). À traiter comme correction de **définition**,
  pas de seuil-perf.

## growth_risk_on potentiellement trop strict

- Signature exige `vix_level < 15` : satisfait **17.5 %** des jours (p50 VIX = 18.96). Beaucoup de
  marchés haussiers calmes ont un VIX 15-20 → exclus.
- **Constat** : « calm risk-on » devrait tolérer une **bande de vol** (ex. VIX < 18-20) plutôt
  qu'un seuil dur < 15, tout en gardant la condition crédit (HY OAS < 300 bps, désormais correcte).
- credit_stress level support : HY OAS max **461 bps < 500** sur la fenêtre → credit_stress level
  rarement atteint = **couverture de données** (pas de blowout 2023-2026), pas un mauvais seuil.

## Conclusion (diagnostic, pas calibration)

Les faiblesses restantes (rates 2022, growth strict) sont des **questions de définition
économique** :
- rates_stress : ajouter une composante de **dérive persistante** des taux.
- growth_risk_on : **bande de vol** plutôt que seuil dur VIX < 15.
**On ne calibre pas sur la performance** ; ces propositions se valident sur la cohérence + les
épisodes, en Step suivant, après décision de taxonomie (Step 83).
