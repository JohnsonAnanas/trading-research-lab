# Step 71 — First Read-Only Regime Snapshot

> ⚠️ **NOT A TRADING SIGNAL.** Observation read-only de l'état de marché. Seuils **illustratifs,
> non calibrés**. Aucune recommandation d'achat/vente ni d'allocation. Aucun backtest, aucune
> stratégie.

## Conditions

Panel Step 70 = **WARN** (pas BLOCKED, 0 FAIL) → le monitor a tourné en lecture seule sur les
**30 features réelles** (asof 2026-06-08).

## Snapshot

| champ | valeur |
|---|---|
| primary_regime | **sideways_choppy** |
| secondary_regimes | (aucun) |
| confidence | **0.5** (faible) |
| severity | low |
| transition_risk | **0.0** |
| missing_features | 0 |
| is_trade_signal | **False** |

**Evidence** : « aucune signature de régime active n'a atteint le seuil ; les inputs sont sans
direction nette ». Concrètement, sous les seuils illustratifs, aucune signature directionnelle ne
se déclenche (ex. la signature « calm risk-on » exige VIX < 15, or VIX ≈ 18.9 ; le crédit est
serré mais la vol n'est pas assez basse pour un risk-on franc, ni assez haute pour un choc).

## Lecture des données (descriptive, sans trade)

- Tendance prix : SPY & QQQ > SMA200, growth en tête (qqq−spy 63j ≈ +0.078) ; retours 63j positifs.
- Crédit : HY OAS 2.76 % (serré), Δ légèrement négatif (en détente) ; IG idem.
- Conditions financières : NFCI −0.49 (plus souples que la moyenne).
- Taux : courbe 10y-2y **+0.38** (non inversée), DGS10 4.55.
- Vol : VIX 18.92, term structure **contango +9.9 %** (pas de stress aigu).
- Liquidité : net liquidity ~5.83 T$, Δ4w légèrement positif. Inflation : breakeven 2.47 %, en repli.

→ Tableau **globalement constructif mais sans signature forte** ⇒ classé `sideways_choppy` /
confiance faible par les règles illustratives. **Ce n'est pas un avis ; c'est une mesure.**

## Caveats

- Seuils **illustratifs / non calibrés**.
- known_at non-PIT pour prix/FRED/CBOE ; OAS historique ~3 ans.
- Les règles du monitor v0 sont volontairement simples (Step 49), non optimisées.

## Confirmations

✅ no buy/sell · ✅ no allocation · ✅ is_trade_signal=False · ✅ no-strategy/backtest. JSON :
`step71_readonly_regime_snapshot.json`.
