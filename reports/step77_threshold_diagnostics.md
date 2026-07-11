# Step 77 — Threshold / Rule Diagnostics (No Optimization)

> ⚠️ **Diagnostic seulement. AUCUNE calibration, AUCUNE recherche du « meilleur seuil », AUCUN
> PnL.** On constate les faiblesses des règles v0 ; on ne les optimise pas.

_Sur la timeline 2020-2026 (1616 jours). Détail : `step77_regime_rule_health.csv`._

## Santé globale

- `sideways_choppy` : **48.5 %** des jours (régime par défaut quand aucune signature ne franchit
  le seuil).
- `low_confidence (<0.6)` : **49.8 %** des jours.
- `unknown` : 1.3 % (début d'historique, features prix indisponibles avant ~mi-2020).
- changements de régime : 216 (13.4 %).

## Régimes JAMAIS déclenchés (seuils trop stricts / bug d'unité)

1. **`credit_stress` — BUG D'UNITÉ.** La signature exige `hy_oas_change_20d > 100` et
   `hy_oas_level > 500` (**points de base**), or les données ALFRED OAS sont en **pourcent**
   (HY OAS ≈ **2.76** = 276 bps). ⇒ `level > 500` et `change > 100` **structurellement
   impossibles** → credit_stress ne peut jamais se déclencher. **À corriger** (×100 ou seuils en %)
   — diagnostic, pas corrigé ici.
2. **`recovery`** — signature `hy_oas_change_20d < -50` (bps) **+** `spy_return_63d > 0` : même
   problème d'unité OAS (change en % ≈ ±0.05, jamais < −50) ⇒ jamais déclenché.
3. **`deleveraging`** — signature exige `40 < hy_oas_change_20d <= 100` (bps) : idem, impossible
   en unités %.

→ **Les 3 régimes jamais déclenchés dépendent tous du seuil OAS en bps** vs données en %. C'est
**la** correction prioritaire (unités crédit), à faire avant toute calibration.

## Régimes sous-détectés

- `rates_stress` (0.8 %) : `dgs10_change_20d > 0.5` (pp sur 20 j) trop strict pour des hausses de
  taux étalées (2022 monté graduellement) → 2022 classé sideways.
- `growth_risk_on` (7.4 %) : exige `vix_level < 15` ; VIX souvent ≥ 15 ⇒ beaucoup de jours
  constructifs tombent en sideways.

## Régimes éventuellement trop fréquents

- Aucun > 60 %. `sideways_choppy` 48.5 % = **fallback** (pas une signature), reflète surtout
  l'absence de déclenchement des autres règles (cf bug crédit + seuils stricts).

## Conclusion (diagnostic)

Les règles v0 sont **trop strictes / mal unitées** côté crédit (bug bps/%), trop strictes côté
taux/vol, d'où un excès de `sideways`/low-confidence. **Ce ne sont pas des seuils à optimiser sur
la perf** : ce sont des **corrections de correction d'unité et de définition** à traiter en amont
(Step 78 backlog). On ne calibre pas ici.
