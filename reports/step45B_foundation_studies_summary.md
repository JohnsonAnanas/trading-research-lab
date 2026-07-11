# Step 45B — Foundation Studies Summary

_2026-06-08. Synthèse du Step 45B (et rappel du 45A). No-code : 16 documents markdown +
1 CSV créés, aucune ligne exécutable, aucun fichier legacy modifié._

## Files Created

### Step 45A (isolation legacy — exécuté)
- Déplacements (renommages C:, réversibles) : `outputs/` → `legacy/whale_trader/` ;
  `C:\WhaleTrader` → `legacy/whale_trader_scheduled_copy/` ; `audit.jsonl`, `.audit-key`,
  `uploads/` → `legacy/`.
- Tâche planifiée `WhaleTraderDaily` **désactivée** (non supprimée).
- Structure créée : `studies/{00_foundation,01_market_knowledge,02_data_map,03_research_protocol,04_infrastructure_design,05_experiment_backlog}`, `reports/`.

### Step 45B (fondations — créés)
1. `README.md`
2. `studies/00_foundation/project_transition.md`
3. `studies/00_foundation/study_manifest.md`
4. `studies/00_foundation/trading_lab_vision.md`
5. `studies/00_foundation/research_principles.md`
6. `studies/01_market_knowledge/asset_classes_map.md`
7. `studies/01_market_knowledge/instruments.md`
8. `studies/01_market_knowledge/market_mechanics.md`
9. `studies/02_data_map/data_source_map.md`
10. `studies/02_data_map/data_priority_matrix.csv`
11. `studies/03_research_protocol/hypothesis_protocol.md`
12. `studies/03_research_protocol/backtest_standards.md`
13. `studies/03_research_protocol/edge_validation_gates.md`
14. `studies/04_infrastructure_design/lab_architecture_questions.md`
15. `studies/04_infrastructure_design/future_system_blueprint.md`
16. `studies/05_experiment_backlog/research_axes_backlog.md`
17. `studies/05_experiment_backlog/legacy_lessons_from_whale_trader.md`
18. `reports/step45B_foundation_studies_summary.md` (ce fichier)

**Precondition inputs notés "missing" puis créés** : `README.md`,
`studies/00_foundation/project_transition.md`, `studies/00_foundation/study_manifest.md`
n'existaient pas (le nouveau projet partait vide) — créés dans ce step.

## Main Decisions

- **Nouveau projet = Trading Lab** (knowledge-driven research lab), racine `/stocks`.
- **Ancien projet = legacy**, gelé, lecture seule, non relancé.
- **Pas de code avant les études** ni avant les méta-décisions d'infra.
- **Recherche structurée** par : connaissances (market knowledge) + données (data map) +
  protocoles (hypothesis/backtest/gates).
- **Pivot de focus** : abandon du single-name « whale » comme signal primaire (réfuté en
  Phase 13-14) au profit de **macro/régime, cross-asset, vol, trend** sur instruments
  liquides.
- **Gates formels** IDEA → … → CAPITAL_CANDIDATE / RETIRED ; le capital n'est franchi
  qu'avec **validation humaine explicite**.

## Knowledge Areas (résumé)

Trois piliers documentés : (1) **classes d'actifs & familles d'opportunités**
(primes de risque, momentum, mean-reversion, macro/régime, flows, événementiel) ;
(2) **instruments** (actions, ETF, futures, options, taux, FX — quoi/qui bouge le
prix/liquidité/risques/données) ; (3) **mécaniques de marché** (24 notions, de log
returns à reflexivity, format déf→formule→usage→piège).

## Data Priorities — Top 10

1. **OHLCV prices** (P1) — fondation de tout.
2. **Macro / FRED** (P1) — le régime domine ; gratuit, profond.
3. **Rates / yield curve** (P1) — discount rates + régime.
4. **Credit spreads** (P2) — thermomètre de risque avancé (gratuit, FRED).
5. **Volatility data** (P2) — VRP + régime de vol.
6. **ETF flows** (P2) — positioning / flux forcés.
7. **Earnings revisions** (P2) — facteur documenté.
8. **Options chains** (P2) — positioning/skew/gamma (exigeant).
9. **Central bank / net liquidity** (P2) — driver macro (gratuit).
10. **Fundamentals point-in-time** (P3) — value/quality.

> 9 des 10 prioritaires sont **gratuites ou peu chères** (FRED domine) → on peut bâtir une
> base sérieuse à coût quasi nul.

## Top 10 — Notions financières prioritaires

1. Returns simple vs log + compounding (volatility drag).
2. Volatility (realized vs implied).
3. Drawdown & path dependency.
4. Correlation, beta & factor exposure (ne pas confondre alpha et bêta).
5. Momentum / time-series momentum (trend).
6. Mean reversion.
7. Volatility risk premium & skew.
8. Yield curve, discount rate & credit spread (chaîne de pricing macro).
9. Liquidity premium & coûts de microstructure.
10. Reflexivity, flows & positioning.

## Top 10 — Axes de recherche prioritaires

1. Macro liquidity / rates / credit (régime) — P1.
2. Cross-asset signals — P1.
3. Volatility / options (VRP) — P2.
4. Momentum / trend — P2.
5. ETF flows / positioning — P2.
6. Earnings revisions — P2.
7. Sector leadership / breadth — P3.
8. Value / quality / factor premia — P3.
9. Defensive / cash regimes (overlay) — P3.
10. 13F / Form 4 positioning (contexte, pas timing) — P3.

## Research Protocol (résumé)

Cycle en 13 étapes (observation → thèse+mécanisme → données PIT → hypothèse falsifiable →
design → benchmark → coûts → in-sample → out-of-sample → walk-forward → stress régimes →
shadow → promotion). Template d'hypothèse imposé (`mechanism` et `invalidation_rule`
obligatoires). 18 standards de backtest (no-lookahead, survivorship, point-in-time, coûts,
walk-forward ≥2/3 folds, multiple-testing, shadow 30-60j). 8 gates de validation.

## Infrastructure Questions (top décisions à prendre)

1. **Point-in-time** (bitemporel) — le choix le plus structurant.
2. **Stockage & versioning** (parquet + catalogue ; partitions immuables).
3. **Registre d'expériences** (remplacer la convention `stepNN` qui a explosé).
4. **Frontière dure research / execution** (la recherche ne déclenche jamais d'ordre).

Architecture cible : 10 couches (knowledge → data → feature → thesis → experiment →
backtest → validation → monitoring → execution[futur] → reporting).

## Legacy Lessons (résumé)

**Garder** : garde-fous paper-only, no-lookahead, walk-forward comme filtre dur, verdicts
chiffrés honnêtes, monitoring/shadow mature, ancrage académique, discipline coût-effort.
**Ne pas refaire** : single-name whale comme signal primaire (Form 4 train −19,98 %/test
+0,93 %), fenêtres mono-régime bull, ignorer le pattern test≫train (gap 86 pts), optimiser
des paramètres sans correction multiple-testing, **redécouvrir du bêta** et l'appeler
stratégie (B_qqq_or_gld DD 30 % > SPY), laisser le projet devenir un tas de scripts (2
copies, 116 reports), dériver de thèse sans décision explicite.

## Validation (garde-fous du step)

- [x] Aucun fichier legacy modifié.
- [x] Aucun fichier legacy déplacé/supprimé après l'archivage 45A.
- [x] Aucune DB modifiée.
- [x] Aucun code exécutable créé (markdown + 1 CSV).
- [x] Fichiers créés listés ci-dessus.

## Recommended Step 45C

**Legacy Code Salvage Audit.** Pas pour déplacer davantage, mais pour **décider froidement,
brique par brique**, ce qu'on récupère du legacy et ce qu'on abandonne :

- **Candidats à récupérer** : moteur de backtest event-driven (`backtest/`), garde-fous
  d'exécution paper-only (`execution/`), couche monitoring/shadow, adapters de données
  (SEC, market). À **auditer** pour no-lookahead, qualité des coûts, et découplage
  features↔thèse.
- **À abandonner** : la thèse whale single-name comme cœur, la prolifération `stepNN`, la
  double copie, les scripts dispersés, le scoring couplé.
- **Livrable 45C** : une matrice `salvage / refactor / drop` par module, qui alimente le
  `future_system_blueprint.md` et débloque la première vraie décision d'infra
  (point-in-time + stockage). **Toujours no-code** jusqu'à ce que ces décisions soient
  prises.

> Après 45C, on aura répondu : que veut-on construire (45B) ✓, que doit-on comprendre
> (45B) ✓, quelles données (45B) ✓, comment tester proprement (45B) ✓, quelles erreurs ne
> plus refaire (45B) ✓, **et que récupère-t-on du legacy (45C)**. Alors seulement : Step
> 45D = première décision d'architecture data + premier socle de données P1 (OHLCV + FRED).
