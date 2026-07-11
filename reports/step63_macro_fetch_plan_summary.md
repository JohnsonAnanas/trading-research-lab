# Step 63 — Macro / Rates / Credit / Vol Fetch Plan (No Fetch)

_Plans auditables pour l'acquisition des séries macro/taux/crédit/vol du futur Market Regime
Monitor. **Aucun fetch, aucune donnée, aucun token, aucun régime, aucun signal, aucune stratégie,
aucun backtest.** Plans **metadata only**._

## Pourquoi pas de fetch encore

On prépare et on rend **auditable** l'acquisition macro avant de la lancer (comme Step 53/56 pour
les prix). Le réseau est impossible par défaut (`network_allowed=False`, aucun import HTTP). Le
fetch réel viendra sous GO explicite (Step 64+).

## Séries planifiées (12)

**ALFRED vintages (vintage_required=True, 7)** : WALCL, RRPONTSYD, WTREGEN, NFCI, BAMLH0A0HYM2
(HY OAS), BAMLC0A0CM (IG OAS), T5YIE.
**FRED latest quasi-final (caveat, 3)** : DGS10, DGS2, SOFR.
**CBOE volatilité (2)** : VIX, VIX3M.

Plan déterministe : `step63_macro_fetch_plan.json` (12 requêtes) ; matrice :
`step63_macro_series_matrix.csv`.

## ALFRED vs FRED — distinction

- **ALFRED** = voie **robuste/PIT** pour les séries **révisables** (balance sheet, NFCI, OAS,
  breakevens) : `known_at = release time`, `point_in_time_support=True`. La validation refuse une
  requête ALFRED sans `vintage_required`.
- **FRED latest** = accepté **uniquement** pour DGS10/DGS2/SOFR (taux quotidiens quasi-finaux),
  chacun avec un `vintage_false_justification` explicite. La validation refuse un FRED-latest
  non justifié.

## VIX / CBOE caveat

Accès CBOE **incertain** (CSV public `cdn.cboe.com` vs payant). Chaque requête CBOE porte un
caveat d'accès ; URL **candidate** (string only, non appelée, à vérifier avant fetch).

## Dépendances critiques de features (Step 48)

- HY OAS `BAMLH0A0HYM2` → `hy_oas_level`, `hy_oas_change_20d` (précurseur crédit central).
- Net liquidity `WALCL/RRPONTSYD/WTREGEN` → `net_liquidity_walcl_rrp_tga`, `net_liquidity_change_4w`.
- Courbe `DGS10/DGS2` → `yield_curve_10y_2y` (+ niveaux/variation).
- `T5YIE` → breakevens ; `NFCI` → conditions financières ; `BAMLC0A0CM` → IG ; `SOFR` → funding.
- `VIX/VIX3M` → niveau, variation, **term structure** (backwardation).
Couverture : les 12 requêtes mappent uniquement des `feature_id` du catalogue Step 48 (testé).

## GO requirement / no-network

`requires_explicit_go=True` et `network_allowed=False` sur le plan **et** chaque requête.
`assert_no_network(plan)` passe. Modules builder **sans import réseau** (vérifié AST).

## Tests

`python -m unittest discover -s tests` → **505 OK, 7 skipped** (475 → 505, +30). Import-boundary
`src` exit 0, `import_boundary_bad` exit 1.

## Garde-fous Git/données

`git status` ne montre que code/tests/docs/reports ; aucune `data/lake/*`, aucun
`*.db/*.sqlite/*.parquet/*.duckdb` ; aucun token/clé API.

## Recommandation — Step 64

Implémenter les **exécuteurs de fetch macro** (dry-run / no-network d'abord), et trancher la
méthode d'accès : FRED/ALFRED public sans token quand possible (clé optionnelle pour ALFRED API),
décision source CBOE pour VIX/VIX3M. **Aucun fetch sans GO explicite ; toujours aucun regime
monitor.**
