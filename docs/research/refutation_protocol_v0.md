# Refutation Protocol v0 (Step 104)

> ⚠️ **On tue une hypothèse AVANT tout backtest.** Une hypothèse n'a pas le droit de devenir
> stratégie tant qu'elle n'a pas survécu à une réfutation **conceptuelle + data + PIT**. **Aucun
> rendement forward, aucun PnL.**

_Code : `src/trading_lab/research/refutation.py`._

## Critères de mise à mort / mise en attente

| critère | type | effet | détection |
|---|---|---|---|
| **contradiction économique** | conceptuel | **KILL** | jugement humain (`ECONOMIC_CONTRADICTIONS`) |
| **tautologie / quasi-tautologie** | conceptuel | **KILL** | `false_positive_risk` mentionne « tautolog… » |
| **non-distinction** (footprint features ~identique à une autre) | conceptuel | **KILL** | Jaccard des features ≥ 0.9 |
| **dépendance données payantes** (ex. options) | data | **NEEDS_DATA** | `paid_data=True` |
| **absence de couverture** (feature libre manquante) | data | **NEEDS_DATA** | feature absente du panel |
| **signal trop rare** (état référencé < 0.5 % des jours) | data | **NEEDS_DATA** | fréquence dans la timeline |
| **historique trop court** (dépend d'OAS PIT, 2023+) | PIT/data | **WATCH** | dépendance `hy_oas_*`/`ig_oas_*` |
| **dépendance non-PIT au cœur** | PIT | **flag** (pas kill si étiqueté) | `pit_dependency=labelled_non_pit_proxy` |

## Tiers

- **KILL** : mort conceptuelle (contradiction, tautologie, non-distinction). On ne la teste jamais.
- **NEEDS_DATA** : idée valable mais bloquée (données payantes/manquantes, ou trop rare pour être
  validée sur l'historique actuel).
- **WATCH** : couverte mais pas encore validable (historique OAS court, fréquence/définition trop
  faible) — à revisiter quand les fondations s'étoffent.
- **RESEARCH_READY** : couverte, stable, assez fréquente, distincte, PIT-compatible (PIT ou proxy
  étiqueté). **Peut** passer à une future expérimentation — **toujours pas** une stratégie.

## Règle d'or

Survivre à la réfutation **ne prouve pas** un edge. Cela autorise seulement à **concevoir un test
honnête** (cf `backtest_readiness_checklist_v0.md`). La performance n'est **jamais** un critère de
réfutation à ce stade (on n'a pas encore le droit de la regarder).
