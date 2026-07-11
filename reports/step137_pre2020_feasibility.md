# Step 137 — Pre-2020 Feasibility Check (no fetch unless separate GO)

> ⚠️ **Aucun réseau ici.** On évalue, à partir des dates d'inception connues et de ce qui est déjà
> dans le lake, ce qu'une extension pré-2020 permettrait — **sans nouvelle architecture**.

## Ce qui existe déjà dans le lake

- Tiingo OHLCV **2020-01 → 2026-06** pour les 19 ETF (8 base + 11 secteurs). Démarrage = notre
  `start_date` de fetch (Step 57/88), **pas** une limite de Tiingo.
- VIX/VIX3M déjà profonds (1990/2009, CBOE). FRED/ALFRED macro déjà profonds (sauf SOFR 2018, OAS
  PIT ~3 ans).

## Les ETF sectoriels peuvent-ils remonter avant 2020 via Tiingo sans nouvelle archi ?

**Oui, jusqu'à leur inception** — Tiingo sert l'historique complet ; il suffit d'un `start_date`
antérieur dans le **même** plan de fetch (Step 57 pipeline). **Mais** la breadth 11-secteurs est
plafonnée par **XLC (2018-06)** et XLRE (2015-10). Donc :

| extension visée | faisable sans archi ? | limite |
|---|---|---|
| 11 secteurs → **2018-06** | ✅ oui (Tiingo, même pipeline) | XLC inception |
| 11 secteurs → 2015 | ❌ (XLC n'existe pas) | impossible à 11 secteurs |
| 9 secteurs → ~1999 | ✅ techniquement | **change la définition H09** → nouvelle hypothèse |
| SPY/QQQ/HYG/TLT/SHY → 2007 | ✅ | utile pour d'autres hypothèses, pas pour la breadth H09 |

## Verdict de faisabilité

- **Extension H09 utile = 2018-06** (Tiingo, gratuit, même architecture, **sous GO fetch séparé**).
  Gain : le selloff Q4-2018 (un épisode de marché supplémentaire) + cohérence 2018-2020.
- **Pré-2018 pour H09 = non faisable** sans redéfinir la breadth (→ ce serait une autre hypothèse à
  pré-enregistrer, pas H09).
- **Rien n'est fetché ici.** Toute extension exige un **GO fetch explicite** (réseau + token).

→ Recommandation : ne **rien** fetcher maintenant ; d'abord laisser les 3 épisodes OOS mûrir
(Step 133). Si, plus tard, on veut plus de puissance **pour H09**, le seul gain propre est
2018-06→2020 via Tiingo, sous GO.
