# Step 76 — Historical Event Validation (Qualitative)

> ⚠️ Validation **qualitative** sur épisodes **pré-déclarés**. **Aucune optimisation sur
> performance, aucun PnL, aucun signal.** On vérifie seulement si les régimes détectés sont
> *plausibles* vs des épisodes connus.

_Fenêtres décidées **avant** de regarder les résultats (`EVENT_WINDOWS`, Step 76 code)._

## Résultats

| épisode | fenêtre | régime dominant | top-2 | attendu | statut |
|---|---|---|---|---|---|
| COVID crash | 2020-02-19→03-23 | **volatility_shock** | volatility_shock, sideways | vol/delev/credit/liquidity | ✅ plausible |
| Recovery | 2020-04→2021-12 | inflation_commodity | inflation, sideways | recovery/growth/bubble | ⚠️ review |
| Inflation/rates shock | 2022-01→10 | sideways_choppy | sideways, recession | rates/inflation/delev/credit | ⚠️ review |
| Banking stress | 2023-03-08→31 | sideways_choppy | sideways, recession | credit/vol/liquidity | ⚠️ review |
| AI/growth leadership | 2023-06→2024-12 | sideways_choppy | sideways, **growth_risk_on** | growth/bubble/broadening | ✅ plausible |
| Recent | 2025-01→2026-06 | sideways_choppy | sideways, inflation | (ouvert) | open |

Matrice : `step76_event_window_matrix.csv`.

## Lecture honnête

- ✅ **COVID 2020** : choc de volatilité **bien capté** (features VIX disponibles dès le début car
  l'historique VIX remonte à 1990).
- ✅ **AI/growth 2023-2024** : growth_risk_on apparaît en top-2 (leadership growth détecté).
- ⚠️ **Recovery 2021** étiquetée `inflation_commodity` : défendable (reflation 2021 = breakevens +
  commodities en hausse) mais ne correspond pas à l'attente « recovery/growth » → à revoir.
- ⚠️ **Rate shock 2022** : majoritairement `sideways_choppy`, `rates_stress` quasi absent (0.8 %
  global) → **le régime rates_stress est sous-détecté** (seuil dgs10_change_20d>0.5 trop strict
  pour des hausses étalées).
- ⚠️ **Banking stress 2023** : `credit_stress` **jamais déclenché** → cause = **unités OAS**
  (voir Step 77 : données en %, seuils en bps).

→ Le monitor décrit **certains** grands épisodes (vol COVID, leadership growth) mais **manque**
clairement le stress de taux 2022 et le stress crédit 2023.
