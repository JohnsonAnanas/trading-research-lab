# Step 81 — Event Validation v1 (post unit-fix)

> ⚠️ Validation **qualitative**, épisodes **pré-déclarés**. Aucune optimisation/PnL/signal.

_Revalidation des fenêtres après correction d'unité (Step 79)._

## v0 vs v1

| épisode | v0 statut | v1 dominant / top-2 | v1 statut |
|---|---|---|---|
| COVID crash 2020 | plausible | volatility_shock / sideways | ✅ plausible |
| reflation/recovery 2020-2021 | review | inflation_commodity / sideways | ⚠️ review |
| inflation/rates shock 2022 | review | sideways / recession | ⚠️ review |
| banking/credit stress 2023 | review | sideways / recession | ⚠️ review |
| AI/growth leadership 2023-2024 | plausible | sideways / broadening | ✅ plausible |
| recent 2025-2026 | open | sideways / inflation | open |

## Banking/credit 2023 : pourquoi toujours « review » ?

C'est un **problème de DONNÉES, pas de seuil** : les OAS crédit PIT (ALFRED) **commencent le
2023-06-09**, soit **après** le stress bancaire de **mars 2023**. La fenêtre est donc **vide en
OAS** → le monitor ne peut pas voir le stress crédit de mars 2023. Sur la partie couverte
(2023-06+), HY OAS est resté ≤ 461 bps (jamais > 500) → pas de credit_stress. **Diagnostic** :
data coverage (OAS court + démarrage post-mars-2023), pas un bug de seuil ni de taxonomie.

## Ce que le fix a changé

Le fix d'unité **rend credit_stress/recovery possibles** (cf Step 80 : recovery 13 j, credit_stress
2 j) — mais les **épisodes de stress crédit majeurs (2020, mars 2023) sont hors couverture OAS**,
donc invisibles. La carte est désormais **correcte en unité** mais **limitée par l'historique
crédit**.

## Reste « review »

- **rates 2022** : toujours sous-détecté → **définition** `dgs10_change_20d>0.5pp` trop stricte
  (cf Step 82), pas un problème d'unité.
- **reflation 2021** : étiquetée inflation_commodity (défendable) vs attente recovery/growth.
