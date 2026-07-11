# Step 112 — PIT Strict Panel vs D+1 MVP (diff)

> ⚠️ **Read-only. Aucun PnL.** Compare le panel sous `known_at` strict (calendrier de marché,
> next-session) au D+1 calendaire MVP.

## Résultat : la carte ne bouge pas

| mesure | MVP (D+1 cal) | strict (next-session) |
|---|---|---|
| n_dates | 1616 | 1616 |
| jours de label de régime différents | — | **0 / 1616** |
| no_clear_signal % | 24.13 | 24.13 |
| availability shift par feature | — | ≈ 0 (cf CSV) |

`step112_feature_availability_shift.csv` : présence par feature MVP vs strict (deltas ~nuls).

## Pourquoi 0 différence (et pourquoi c'est sain)

Sur une **grille de jours de bourse** avec des **données de jours de bourse** (Tiingo/CBOE/FRED
n'ont pas de barres week-end), « close connu à la prochaine session » et « D+1 calendaire »
donnent **la même visibilité** à chaque date de bourse : l'écart entre les deux ne couvre que des
jours **non-bourse**, sur lesquels aucune date de la grille ne tombe. Autour des **jours fériés**,
le décalage existe mais ne fait basculer **aucun** label.

→ **Constat honnête** : le D+1 MVP n'introduisait **pas** de lookahead au niveau des labels
quotidiens. Le PIT strict est néanmoins adopté (défendabilité + correction autour des fériés +
prérequis backtest), mais il **ne change pas** la carte observée.

## Garde-fous

`known_at_mode = strict_market_calendar` (Step 111). ALFRED reste `realtime_start` ; FRED utilise
le next-session ouvré comme **proxy de release-lag documenté** (cf `pit_hardening_design.md`).
Tests : pas de close same-day, week-end/férié gérés (`test_historical_panel`,
`test_market_calendar`).
