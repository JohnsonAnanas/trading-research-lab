# Step 100 — Lab Milestone Memo: Daily Market Intelligence v1

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL / NOT ADVICE.** Read-only ; seuils illustratifs ; aucun PnL,
> backtest, buy/sell, allocation. Étape-jalon (Step 100).

_Bilan du pack 93-100 : proxy crédit long étiqueté, régime `early_cycle_reflation`, monitor v4,
rapport quotidien md+JSON, décision options._

## 1. La carte v4 est-elle meilleure que v3 ?

**Oui, chirurgicalement.** v4 ajoute `early_cycle_reflation` (**57 jours, dont 40 en 2021**) + les
features proxy crédit, et fait baisser `no_clear_signal` **26.6 % → 24.1 %**. Le reste de la
distribution est stable (pas de régression) : l'amélioration vient combler une **phase manquante**
(reprise early-cycle), pas réécrire la carte.

## 2. Le trou crédit est-il réduit sans mensonge méthodologique ?

**Oui.** Le proxy prix HYG **voit les 3 stress crédit majeurs** que l'OAS PIT ne couvre pas
(drawdown HYG **−22 % COVID-2020, −20 % 2022, −17 % banking-2023** ; OAS PIT ne commence que
2023-06). C'est **honnête par construction** : chaque feature proxy est étiquetée
`credit_proxy_price_based` / `not_oas_pit`, l'OAS reste la **vérité PIT**, et le proxy ne le
**remplace jamais** (cf `docs/data/credit_context_policy.md`). Le prix est non-PIT par nature — zéro
confusion possible avec l'OAS.

## 3. Reflation 2021 est-elle mieux comprise ?

**Oui.** Le monitor distingue désormais la **sous-phase early-cycle du début 2021** (40 jours
reflation : rotation cyclique, taux montant d'une base basse ~1 %, crédit bénin via proxy) de
l'**inflation franche de H2-2021**. La fenêtre 18 mois reste dominée par `inflation_commodity` —
**économiquement correct** (séquence reflation → inflation) — mais la séquence est maintenant
lisible, pas écrasée en « inflation » ou « no_clear ».

## 4. Le rapport quotidien est-il assez clair pour un usage quotidien ?

**Oui.** `reports/daily_market_intel_latest.md` (+ `.json` schéma stable) donne : asof,
primary/secondary, confidence, **evidence positive**, contradictions, **raison no_clear** si
applicable, **fraîcheur des données**, caveats par source, et **ce qui a changé vs jour précédent**.
`is_trade_signal=false`, jamais buy/sell/allocation. Lisible et exploitable **en observation**.
(Exemple courant 2026-06-08 : `growth_risk_on`, confiance 0.5.)

## 5. Quelle donnée payante a le meilleur ROI ?

**Options / vol surface** (skew 25Δ, term structure IV, put/call, gamma) — précurseurs directs des
régimes les plus faibles (`volatility_shock`, `deleveraging`, `bubble_euphoria`). **MVP bas coût** :
ThetaData / Polygon EOD SPX/SPY (~$80-200/mo). **OptionMetrics** = référence mais trop cher
maintenant. **Décision : ne pas payer tout de suite** — VIX/VIX3M couvrent déjà une partie, et on
n'achète qu'avec une **hypothèse d'edge écrite + GO budget** (cf `step99_options_data_decision.md`).

## 6. Prêt pour la phase « hypothèses d'edge » ou encore des fondations data ?

**Prêt à *formuler et screener* des hypothèses d'edge en read-only** — les fondations d'observation
sont solides : prix + macro PIT + vol + breadth sectorielle + proxy crédit, carte historique v4
auditée (no-lookahead), rapport quotidien. **MAIS pas prêt pour backtest/validation d'edge**, qui
exige d'abord :
- une **politique known_at PIT réelle** (clôture + délai), pour rendre la couche backtest-ready ;
- éventuellement la **surface options** pour les régimes de stress.

**Recommandation** : ouvrir une phase **« edge hypothesis lab » read-only** (générer des hypothèses
**falsifiables** à partir de la carte — ex. « le passage X→Y précède une expansion de dispersion »)
**en parallèle** du durcissement known_at PIT. **Aucun backtest ni capital** tant que (a) le PIT
strict n'est pas en place et (b) une hypothèse n'a pas survécu à une réfutation read-only.

## Ce qu'on ne fait PAS

❌ stratégie/signaux/allocation · ❌ backtest/PnL/rendements forward · ❌ calibrer sur la perf ·
❌ traiter un label comme actionnable · ❌ substituer du non-PIT silencieusement · ❌ legacy ·
❌ payer une donnée sans hypothèse d'edge écrite + GO.

## État du lab au jalon Step 100

Données réelles auditées (19 ETF, taux, macro PIT, vol, breadth, crédit-proxy) · carte régimes v4
read-only (15 régimes, taxonomie honnête no_clear/sideways) · rapport quotidien md+JSON ·
**653 tests OK** · frontières d'import vertes · **0 stratégie/signal/backtest**. **Fondation
d'observation : complète. Edge : à explorer, sans raccourci.**
