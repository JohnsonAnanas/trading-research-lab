# Step 92 — Decision Memo: Taxonomy v2 + Sector Breadth

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL / NOT ADVICE.** Read-only ; seuils illustratifs ; aucun PnL,
> backtest, buy/sell, allocation.

_Bilan du pack Step 85-92 : taxonomie v1 (no_clear_signal), définitions rates/growth, breadth
sectorielle (fetch + features + audit), monitor v3, reruns v1/v2/v3._

## 1. La séparation no_clear_signal / sideways clarifie-t-elle la carte ?

**Oui, nettement.** L'ancien « sideways_choppy 53 % » était un **fourre-tout**. Décomposé :
**42 % `no_clear_signal`** (le monitor ne sait pas) + **3 % vrai range** (v2), puis avec la breadth
**27 % no_clear / 1.7 % vrai range** (v3). On distingue désormais **« ambigu »** de **« range
réel »** — la carte dit honnêtement quand elle s'abstient.

## 2. 2022 (rates) est-il mieux décrit ?

**Oui.** `rates_stress` 0.6 % → 5.4 % (dérive persistante 63j, qui capte la montée graduelle de
2022 que le seuil 20j ratait), et la fenêtre **inflation/rates 2022 devient *plausible*** en v3
(dominant `inflation_commodity` — overheating/rates), au lieu de no_clear_signal.

## 3. 2023-24 (growth) est-il mieux décrit ?

**Oui.** `growth_risk_on` 2.0 % → 19.9 % (bande VIX<20 + confirmation `tech_vs_market`), et la
fenêtre **AI/growth 2023-2024 redevient *plausible*** (growth en top-2). Le leadership tech est
enfin visible via la breadth.

## 4. La breadth sectorielle réduit-elle l'ambiguïté ?

**Oui — c'est le gain central.** `no_clear_signal` **42 % → 27 %** (−15 pts) ; `broadening_cyclical`
8.5 % → 13.5 % (rotation cyclique confirmée) ; low-confidence 53 % → 48 % ; **+2 épisodes
plausibles**. La breadth transforme des jours « ambigus » en rotations cyclique/défensive ou
leadership tech identifiables.

## 5. Quels régimes restent faibles ?

- **credit_stress** (2 j) et **deleveraging** (0 j) : limités par les **données OAS** (~3 ans, qui
  commencent **après** mars-2023 et n'ont jamais dépassé 461 bps < 500 sur la fenêtre). Pas un bug.
- **recovery** (0.2 %) : écrasé par growth/broadening plus spécifiques (à revoir).
- **banking 2023** : invisible = couverture OAS (data).
- **reflation 2021** : étiquetée inflation_commodity — **lacune de taxonomie** (pas de régime
  « early-cycle reflation » distinct).

## 6. Le monitor est-il prêt pour observation quotidienne v1 ?

**Oui, en read-only avec caveats.** Il distingue ambigu/range, décrit vol (COVID), taux (2022),
leadership (growth/breadth, AI), et **dit quand il ne sait pas** (27 %). Caveats : aveugle au
stress crédit majeur (historique OAS court), known_at non-PIT, seuils illustratifs. **À utiliser
comme observation, jamais comme décision. PAS prêt pour une stratégie** (aucune preuve d'edge).

## 7. Prochaine donnée à plus forte valeur ?

**Options / vol surface** (skew, term structure, put/call, dealer gamma) = **plus forte valeur** :
- précurseurs directs des régimes **les plus faibles** (volatility_shock, deleveraging) et de
  bubble_euphoria — le blueprint Step 47 cite gamma/skew comme précurseurs clés ;
- complète la microstructure que prix+macro+breadth ne voient pas.
- ⚠️ **coût/complexité** : source payante (CBOE/ORATS/Polygon options) — à valider GO/budget.

Ordre conseillé : (a) **étendre le contexte crédit** (proxy HYG/TLT déjà dispo, ou OAS FRED-latest
non-PIT étiqueté) — cheap, comble la pire lacune ; (b) **options/vol surface** — high-value, payant.
*flows* = bruité/laggé ; *earnings/fundamentals* = lents (contexte P3), moins prioritaires pour la
mécanique de régime.

## Ce qu'on ne fait PAS

❌ stratégie/signaux/allocation · ❌ backtest/PnL · ❌ calibrer sur la performance · ❌ traiter un
label comme actionnable · ❌ substituer du non-PIT silencieusement · ❌ legacy.

Backlog : `step92_next_research_backlog.json`.
