# Step 78 — Historical Market Map: Research Decision Memo

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL / NOT ADVICE.** Carte historique read-only ; seuils
> illustratifs non calibrés ; aucun PnL, aucun backtest, aucun buy/sell/allocation.

_Verdict du pack Step 73-78 : known_at policy v0 → panel historique no-lookahead (1616 jours) →
timeline de régimes → validation événements → diagnostics de seuils._

## 1. Le monitor décrit-il correctement les grands épisodes ?

**Partiellement.** Il **capte** : le **choc de volatilité COVID 2020** (volatility_shock dominant)
et le **leadership growth 2023-2024** (growth en top-2). Il **manque** : le **stress de taux 2022**
(classé sideways), le **stress bancaire/crédit 2023** (credit_stress **jamais** déclenché), et
**étiquette mal** la recovery 2021 (inflation_commodity). → carte **utile mais incomplète**.

## 2. Quels régimes sont bien identifiés ?

- **volatility_shock** (COVID) — robuste (VIX + term structure, historique long).
- **inflation_commodity** (reflation 2021-2022) — cohérent.
- **growth_risk_on / broadening_cyclical** — présents quand la vol est basse.

## 3. Quels régimes sont faibles ou confus ?

- **credit_stress, deleveraging, recovery : JAMAIS déclenchés** → **BUG D'UNITÉ** : seuils OAS en
  **bps** (>100 / >500 / <−50) vs données ALFRED en **pourcent** (HY OAS ≈ 2.76). Correction
  prioritaire (cf Step 77).
- **rates_stress** (0.8 %) : sous-détecté (seuil `dgs10_change_20d>0.5` trop strict pour 2022).
- **sideways_choppy** (48.5 %) : surreprésenté car c'est le **fallback** quand rien ne se
  déclenche (aggravé par le bug crédit + seuils stricts) ; 49.8 % de jours en faible confiance.
- **recession** (8.5 %) : à re-vérifier (courbe inversée 2022-2023 → plausible, mais sans
  confirmation crédit à cause du bug d'unité).

## 4. Quelles données manquent encore ?

- **OAS crédit PIT court** (~3 ans, 2023+) — précurseur central.
- **known_at non-PIT** pour prix/FRED/CBOE (gate D+1 MVP, pas clôture+délai réel).
- Pas de **calendrier de bourse** fin (lag = 1 jour calendaire).
- **Breadth sectorielle** / positioning absents.

## 5. Est-ce prêt pour observation quotidienne ?

**Oui en read-only, avec caveats** — et **mieux après correction du bug d'unité crédit** (sinon le
monitor est **aveugle au stress crédit**). En l'état, il décrit la vol et la tendance, pas le
crédit. À utiliser comme **observation**, jamais comme décision.

## 6. Est-ce prêt pour une stratégie ?

**Non.** Raisons : bug d'unité crédit (3 régimes morts), sur-représentation sideways / faible
confiance, seuils non validés, known_at non-PIT, OAS court, **aucune preuve d'edge**. Une carte
read-only n'est pas une stratégie. **Pas de stratégie sans preuve forte + GO explicite.**

## Verdict

La carte **tient partiellement** : elle décrit honnêtement certains épisodes et **révèle ses
propres faiblesses** (bug unité crédit, seuils taux/vol trop stricts) — c'était le but. Elle
devient une **base de diagnostic**, pas encore une base d'edge. Prochaines actions :
`step78_next_research_backlog.json`.

## Ce qu'on ne fait PAS maintenant

❌ stratégie / signaux / allocation · ❌ backtest / PnL · ❌ calibrer les seuils sur la performance ·
❌ traiter un label comme actionnable · ❌ substituer du non-PIT silencieusement · ❌ toucher au legacy.
