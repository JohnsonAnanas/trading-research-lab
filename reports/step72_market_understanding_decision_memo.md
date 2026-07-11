# Step 72 — Research Decision Memo: Market Understanding (Read-Only)

> ⚠️ **NOT A TRADING SIGNAL / NOT ADVICE.** Mémo de compréhension, pas de décision de marché.
> Aucun buy/sell, aucune allocation, aucun backtest, aucune stratégie.

_Synthèse du pack Step 68-72 : premier pipeline réel de compréhension marché (features réelles →
audits indépendants → panel → snapshot régime read-only)._

## 1. Que nous disent les données, sans trading ?

Tableau **globalement constructif mais sans signature directionnelle forte** (asof ~2026-06-08) :
- **Tendance prix** : SPY & QQQ au-dessus de leur SMA200 ; retours 63j positifs (SPY +8.6 %,
  QQQ +16.4 %) ; growth en tête (QQQ−SPY 63j ≈ +0.078).
- **Crédit** : HY OAS 2.76 % (serré), Δ20j légèrement négatif (détente) ; IG idem.
- **Conditions financières** : NFCI −0.49 (plus souples que la moyenne).
- **Taux** : courbe 10y-2y **+0.38** (non inversée) ; DGS10 4.55, DGS2 4.17 ; SOFR 3.63.
- **Volatilité** : VIX 18.92 (légèrement élevé), term structure **contango +9.9 %** (pas de
  stress aigu).
- **Liquidité / inflation** : net liquidity ~5.83 T$ (Δ4w légèrement +) ; breakeven 5y 2.47 %
  (en repli).

Le monitor read-only classe **`sideways_choppy` / confiance faible** : sous des seuils
**illustratifs**, aucune signature ne se déclenche (ex. « calm risk-on » exige VIX < 15, or VIX ≈ 19).

## 2. Quelles forces de marché sont visibles ?

Risk-on modéré (equity uptrend + crédit serré + conditions souples) **tempéré** par une vol pas
basse (VIX ~19) et une inflation/taux encore non négligeables. Pas de précurseur de stress actif
(transition_risk 0.0 : pas d'élargissement crédit, pas de spike vol, pas d'inversion, pas de
drain de liquidité).

## 3. Quelles données manquent encore ?

- **Historique PIT crédit court** : HY/IG OAS limités à ~3 ans (rétention vintage ALFRED).
- **known_at PIT réel** : prix/FRED/CBOE en `fetch_time` MVP (non-PIT) — pas backtest-ready.
- Breadth fine (sector_dispersion proposée, panel sectoriel non ingéré) ; positioning/flows (P4).
- VIX3M historique depuis 2009 seulement (suffisant, mais < VIX 1990).

## 4. Features robustes vs caveatées

- **Robustes (PIT)** : net liquidity, NFCI, breakeven (ALFRED vintages, audit OK).
- **Caveatées non-PIT** : prix (Tiingo), taux FRED, VIX/VIX3M (known_at=fetch_time MVP).
- **Caveat couverture** : HY/IG OAS (~3 ans).
- Toutes **audited indépendamment** (Steps 60/62/69) : **0 FAIL**, écarts ≤ 1e-6/1e-7.

## 5. Le monitor est-il exploitable en observation read-only ?

**Oui, en observation seulement.** Le panel n'est pas BLOCKED (0 FAIL), le snapshot tourne, et il
est explicitement **non-signal** avec seuils **non calibrés**. Il sert à **décrire** l'état, pas à
décider. Il **ne doit pas** être utilisé pour allouer du capital.

## 6. Prochains axes concrets

1. **Politique known_at PIT** (clôture + délai de publication) pour prix/FRED/CBOE → couche
   backtest-ready (remplacer le `fetch_time` MVP).
2. **Contexte crédit long** : décider entre proxy prix HYG/TLT (déjà PIT-propre) et série OAS
   FRED-latest **étiquetée non-PIT** comme contexte ; documenter, jamais en substitution silencieuse.
3. **Distribution de régime read-only sur l'historique** (observation, pas backtest) : appliquer
   le monitor sur les dates passées disponibles pour voir la répartition des régimes et la
   plausibilité des seuils — **sans optimisation, sans trade**.

## 7. Ce qu'on ne doit PAS faire maintenant

- ❌ Construire une stratégie / émettre des signaux / dimensionner des positions.
- ❌ Backtester ou « calibrer pour maximiser » quoi que ce soit.
- ❌ Traiter le label `sideways_choppy` comme actionnable.
- ❌ Substituer silencieusement des données non-PIT à la couche PIT.
- ❌ Toucher au legacy / réactiver l'exécution.

Actions machine-lisibles : `step72_next_research_actions.json`.
