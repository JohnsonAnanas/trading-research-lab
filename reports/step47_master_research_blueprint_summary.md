# Step 47 — Master Research Blueprint Summary

_2026-06-08. Synthèse du gros bloc d'étude (no-code). 14 documents d'étude + 4 rapports
(md/csv/json). Recherche documentaire citée ([`step47_research_source_bibliography.md`](step47_research_source_bibliography.md))._

## 1. Mission exacte du Trading Lab
Un **moteur de recherche d'edges** : découvrir, comprendre, tester et invalider des hypothèses
d'inefficience sur données point-in-time, et ne promouvoir au capital que les rares edges
ayant survécu à une validation hostile. Finalité = **connaissance fiable**, pas une stratégie
rapide. **Pas** un bot, **pas** un projet QQQ/GLD, **pas** paper-first.

## 2. Vrais types d'edges recherchables (11 familles)
Risk premia · behavioral · structural · informational · liquidity · flow-driven · macro
regime · volatility · event-driven · statistical · execution. **Les plus solides** :
primes de risque structurelles + anomalies documentées (momentum, value, quality, low-vol,
VRP, carry), **modulées par le régime macro**, sur instruments liquides. Détail :
[`../studies/09_master_research_blueprint/edge_taxonomy.md`](../studies/09_master_research_blueprint/edge_taxonomy.md).

## 3. Données indispensables
**P1** : OHLCV (raw + total-return reconstruit) · corporate actions · macro **vintages
ALFRED** (PIT) · taux/courbe. **P2** : credit spreads (OAS) · volatilité/VIX term · ETF flows
· options/IV surface. **P3+** : fundamentals PIT, earnings revisions, filings. 9/10 des P1-P2
**gratuites** (FRED/ALFRED domine). Distinction critique **FRED latest (non PIT) vs ALFRED
vintages (PIT)**.

## 4. Champs finance/éco à maîtriser
EMH & behavioral & reflexivity · primes de risque (equity/term/credit/carry/VRP/liquidity) ·
facteurs (Fama-French 5, momentum, quality QMJ, low-vol/BAB) · cycle & régimes monétaires ·
inflation, courbe/duration/convexité, crédit/spreads, liquidité centrale/dollar ·
microstructure & coûts. Détail : [`../studies/09_master_research_blueprint/financial_knowledge_map.md`](../studies/09_master_research_blueprint/financial_knowledge_map.md).

## 5. Régimes de marché à reconnaître (12)
growth risk-on · broadening/cyclical · inflation/commodity · rates stress · **credit stress** ·
**liquidity stress** · **volatility shock** · recession · recovery · sideways/choppy ·
bubble/euphoria · deleveraging. Le régime est le **méta-signal** (il module tout edge).

## 6. Signaux annonciateurs de transition
**HY OAS** (crédit, signal avancé d'equity stress) · **courbe/inversion** (récession, 6-24m) ·
**VIX term structure / backwardation** (vol shock) · **net liquidity** WALCL−RRP−TGA + SOFR
(liquidity stress) · **breadth** (largeur, santé de tendance) · **breakevens** (inflation) ·
**leadership growth↔value** (broadening) · **dealer gamma** (instabilité intraday).

## 7. Familles de stratégies qui valent l'effort
**Explorer maintenant (gratuit, robuste, liquide)** : macro trend cross-asset · cross-asset
risk premia · VRP indices · credit/rates regime overlay · defensive/liquidity overlay (calibré)
· sector breadth (filtre). **Plus tard (payant requis)** : equity factors single-name ·
earnings revisions · options skew. Détail : [`../studies/09_master_research_blueprint/strategy_family_landscape.md`](../studies/09_master_research_blueprint/strategy_family_landscape.md)
et la matrice [`step47_decision_matrix.csv`](step47_decision_matrix.csv).

## 8. Familles probablement à éviter
**Event-driven SEC single-name** (réfuté en legacy ; 13F T+45 ; bruit 10b5-1) · **stat-arb /
pairs** (piège overfit/data-snooping) · **execution/microstructure/HFT** (latence — perdu
d'avance pour un solo) · défensives systématiques non calibrées (saignent en bull).

## 9. Infrastructure nécessaire
data lake PIT (parquet) · source registry (**fait** 46D) · experiment registry (**fait** 45F) ·
**feature store** versionné (à bâtir) · **backtest engine** no-lookahead + coûts (à bâtir) ·
**validation gates** (walk-forward + Deflated Sharpe) (à bâtir) · **market regime monitor**
read-only (à bâtir, **central**) · reporting · execution quarantine (**fait** 45E). Détail :
[`../studies/09_master_research_blueprint/infrastructure_implications.md`](../studies/09_master_research_blueprint/infrastructure_implications.md).

## 10. Roadmap concrète 12 mois (6 phases)
1. **Fondations données** (mois 1-2) — socle P1 PIT. 2. **Compréhension marché** (2-4) — regime
monitor. 3. **Premiers edges simples** (4-6) — 2-3 hypothèses prioritaires. 4. **Validation
robuste** (6-8) — walk-forward + multiple-testing. 5. **Portfolio/risk** (8-10). 6. **Sandbox
paper éventuelle** (10-12) — shadow puis paper sous GO humain. Critères de passage chiffrés :
[`step47_research_roadmap.json`](step47_research_roadmap.json).

## 11. Décisions encore bloquantes (à trancher)
1. **Provider OHLCV survivorship-free** définitif (Norgate vs CRSP vs EODHD) — déclenché par le
   passage au single-name. 2. **polars vs pandas** comme moteur. 3. Granularité du **feature
   store** (matérialisé vs à la volée). 4. Définition opérationnelle du **regime classifier**
   (seuils, signaux retenus). 5. Quand passer du **cost model** proxy à un modèle d'impact.
6. Profondeur d'historique réaliste **au-delà de 2020** (et coût). 7. **Univers PIT** des ETF.

## 12. Prochain step recommandé
**Step 46E — Source-aware ingestion dry-run** (= Phase 1 de la roadmap) : brancher le bootstrap
de sources (46D) sur l'ingestion (46B), refuser un provider non déclaré ou dont le `status`
interdit l'usage historique primaire (Yahoo/Alpaca), Stooq OK sur fixture. Toujours **aucun
fetch réseau**. Puis matérialiser le lake P1 et le feature store v0.

---

## Top 10 — edges à explorer
1. Cross-asset risk premia · 2. Macro trend (TS-momentum) · 3. Volatility risk premium ·
4. Macro/regime overlay (crédit/liquidité) · 5. Trend sur instruments liquides · 6. Low-vol /
betting-against-beta · 7. Value/quality factors · 8. Flow/positioning (gamma, ETF flows) ·
9. Sector leadership/breadth (filtre) · 10. Earnings revisions (différé).

## Top 10 — données prioritaires
1. OHLCV raw · 2. Corporate actions (total-return) · 3. ALFRED macro vintages · 4. Rates/yield
curve · 5. Credit spreads (OAS) · 6. Volatilité/VIX term · 7. ETF flows · 8. Options/IV surface
· 9. Fundamentals PIT · 10. Earnings estimates/révisions.

## Top 10 — notions à maîtriser
1. Log returns/compounding (vol drag) · 2. Volatilité (realized vs implied) · 3. Drawdown &
path dependency · 4. Beta/correlation/factor exposure · 5. Momentum/time-series momentum ·
6. Mean reversion · 7. VRP & skew · 8. Courbe/discount rate/credit spread · 9. Liquidité &
coûts/capacité · 10. Overfitting/multiple-testing (Deflated Sharpe) & régime detection.

## Top 10 — risques méthodologiques
1. Données non-PIT/lookahead · 2. Survivorship · 3. Optimisation de paramètres/overfit ·
4. Backtest mono-fenêtre · 5. Multiple testing sans correction · 6. Croire un Sharpe
spectaculaire · 7. Yahoo adjusted comme vérité · 8. Narrative ≠ edge · 9. Ignorer
coûts/slippage/capacité · 10. Paper trop tôt / redécouvrir du bêta.
