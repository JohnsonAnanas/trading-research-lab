# Step 103 / 105 / 109 — Registry, Screening & Prioritization

> ⚠️ **Read-only research. Structurel seulement — AUCUN rendement forward, PnL, Sharpe, CAGR.**

## Step 103 — Registry integration

20 hypothèses enregistrées dans le RegistryStore (gitignoré) sous **8 thèses** (une par catégorie),
idempotent (upsert). Statut selon couverture features : **19 RESEARCH_READY / 1 IDEA** (H20 dépend
du skew options, absent). Chaque row porte : statement, expected_edge (mécanisme + why-not-beta),
test_design (`FALSIFY IF…`), required_datasets, feature_dependencies, missing_features,
false_positive_risk, horizon, pit_dependency. (`is_trade_signal=false`.)

## Step 105 — Screening (structurel)

Métriques par hypothèse (`step105_hypothesis_screening.csv`) : couverture features, fréquence des
**états référencés** (rareté), stabilité de définition, overlap (Jaccard des features), dépendance
données payantes, risque de lookahead. **Jamais de returns.**

## Step 109 — Prioritization

| tier | n | hypothèses |
|---|---|---|
| **KILL** | 1 | **H14** (crédit-vol = quasi-tautologie : deux proxys du même risk-off) |
| **NEEDS_DATA** | 2 | **H19** (euphorie 0.1 % des jours → trop rare pour valider), **H20** (skew options payant) |
| **WATCH** | 4 | **H03/H12** (dépendent de l'OAS PIT, historique 2023+ trop court), **H05/H15** (même empreinte features vol → à différencier) |
| **RESEARCH_READY** | 13 | le reste |

## Top 5 (seuls autorisés à une future expérimentation)

1. **H13** (credit_stress_proxy) — `hyg_drawdown` voit COVID/2022/banking que l'OAS PIT rate ;
   comble la pire lacune, falsifiable sur épisodes connus.
2. **H11** (breadth_rotation) — `sector_dispersion_63d` pique aux transitions de régime ; marqueur
   de transition testable.
3. **H04** (regime_persistence) — un vrai régime est plus persistant que `no_clear_signal` ;
   run-length, distinct du bêta.
4. **H09** (breadth_rotation) — tech étroit + breadth faible = crowding (pas broad bull) ; fréquent
   (growth ~20 %), distinct.
5. **H07** (cross_asset_confirmation) — la commodity n'est inflation que si l'énergie confirme ;
   filtre de confirmation falsifiable.

> ⚠️ **RESEARCH_READY ≠ edge prouvé.** Cela signifie seulement « structurellement pas mort ». Le
> vrai filtre (performance, deflated Sharpe, OOS) viendra **après** PIT strict — et ces 5 devront
> d'abord passer la checklist `backtest_readiness_checklist_v0.md`. Détail :
> `step109_hypothesis_prioritization.csv`, `step109_prioritization.json`.
