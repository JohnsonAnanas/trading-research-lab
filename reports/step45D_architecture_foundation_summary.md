# Step 45D — Architecture Foundation Summary

_2026-06-08. Première décision d'architecture du Trading Lab. **No-code** : 11 documents
markdown + 1 CSV, aucun exécutable, aucun fichier legacy touché. Transforme les leçons
45B/45C en architecture cible._

## Executive Summary

Le lab repose désormais sur quatre décisions d'architecture (ADR) et un socle de données P1,
tous dérivés des risques identifiés en 45C. **(1)** Un modèle de données **bitemporel** :
chaque fait porte `event_time` + `known_at`, les données révisables sont stockées en
**vintages** (ALFRED-style), et toute requête de recherche lit le monde *tel qu'il était
connu à t*. **(2)** Un **lake parquet en couches** (raw/staged/curated/features/artifacts) +
catalogue **DuckDB** + registre **SQLite**, sur une vraie stack data (**pandas/polars +
pyarrow**, absente du legacy). **(3)** Un **registre d'expériences requêtable** qui remplace
la convention `stepNN` (116 rapports legacy) et rend la recherche cumulative, comparable et
rejouable. **(4)** Une **frontière dure research ║ execution** matérialisée par des packages
et des règles d'import : la recherche n'importe jamais un broker, l'exécution est en
quarantaine, désactivée par défaut, atteignable seulement après robustesse + shadow + **GO
humain**. Le socle **P1** privilégie les données gratuites/peu chères et datables (OHLCV
raw+ajusté, corporate actions, FRED/ALFRED vintages, taux, crédit, VIX, univers ETF,
calendrier). La règle d'or qui sous-tend tout : **aucune feature sans `known_at` ; une
décision à t ne voit que ce qui était connu avant t.** Suite : Step 45E = squelette de repo
(infra, zéro stratégie).

## 10 décisions structurantes

1. Modèle **bitemporel** (`event_time` + `known_at` + vintages) — ADR-0001.
2. **Lake parquet en couches** (raw→staged→curated→features→artifacts) + DuckDB catalog — ADR-0002.
3. **Stack data pandas/polars + pyarrow + DuckDB** (abandon du pur-Python legacy).
4. **Registre d'expériences requêtable** remplace `stepNN` — ADR-0003.
5. **8 statuts d'expérience** (IDEA→DATA_READY→RESEARCH_READY→BACKTESTED→ROBUSTNESS_TESTED→WATCHLIST→CAPITAL_CANDIDATE / RETIRED) mappés aux gates 45B.
6. **Frontière dure research ║ execution** par packages + règles d'import unidirectionnelles — ADR-0004.
7. **`execution_quarantine`** désactivé par défaut, paper-only fortress, GO humain tracé.
8. **Modèle d'entités** séparant `instrument` / `listing`(ticker) / `issuer`.
9. **Lineage obligatoire** (hash/source/version partout), source→rapport.
10. **Socle données P1** gratuit/peu cher et datable (OHLCV raw+ajusté, corp actions, FRED/ALFRED, taux, crédit, VIX, univers ETF, calendrier).

## 10 règles non négociables

1. **Aucune feature sans `known_at`.**
2. Une décision à `t` ne voit que `known_at ≤ t` ; exécution à `t+1`.
3. Donnée révisable = **vintage-aware** ou interdite en recherche causale.
4. Univers **point-in-time avec les morts** (survivorship-free).
5. **Coûts / slippage / turnover** obligatoires dans tout backtest (sinon incomplet).
6. Pas de stratégie **mono-fenêtre** concluante (walk-forward + splits de régime).
7. `research` n'importe **jamais** un broker ni `execution_quarantine`.
8. Exécution **impossible sans GO humain** tracé au registre.
9. `raw` **immuable, append-only** ; versions, jamais d'écrasement.
10. Tout résultat **spectaculaire est suspect par défaut**.

## 10 risques évités (vs legacy)

1. **Lookahead par révisions** → vintages bitemporels.
2. **Survivorship** → univers PIT avec les morts.
3. **Tas de scripts `stepNN`** → registre requêtable.
4. **Recherche déclenchant une exécution** → frontière dure + quarantaine.
5. **Plafond de verre pur-Python** → stack data colonnaire.
6. **Fragmentation multi-SQLite** → lake unifié + catalogue.
7. **Hériter de la thèse whale** → entités/packages neutres.
8. **Backtest non reproductible** → `dataset_snapshot` figé + vintages.
9. **Résultats non auditables** → lineage de bout en bout.
10. **Confusion ticker/instrument** → modèle d'entités explicite.

## 10 questions encore ouvertes

1. Provider OHLCV **survivorship-free** définitif (Norgate payant ? CRSP ? coût ?).
2. **polars vs pandas** comme moteur de calcul principal ?
3. DuckDB suffit-il seul (catalog + compute) ou faut-il un registre SQLite séparé ?
4. Feature store **matérialisé vs calculé à la volée** (et seuil de matérialisation) ?
5. Appartenance d'univers **PIT pour les ETF** (rares delistings mais existent) — comment la modéliser ?
6. ALFRED couvre-t-il **toutes** les séries voulues en vintages (sinon fallback) ?
7. Total-return : **reconstruire soi-même** (raw + corp actions) ou faire confiance à un « adjusted » provider ?
8. Profondeur d'historique réaliste **au-delà de 2020** (tier Alpaca) et son coût ?
9. Cost model : **quand** passer du proxy turnover×bps à un modèle d'impact/capacité ?
10. Échelle : single-machine suffit **combien de temps** ? quand reconsidérer Postgres/cloud ?

## Architecture Implications (rappel)

La discipline du legacy (no-lookahead, garde-fous, audit) devient **structurelle** :
frontière d'imports, bitemporel obligatoire, registre, lineage. Le `studies/` reste la
knowledge layer ; le code (à partir de 45E) matérialise data/features/research/validation/
portfolio/execution_quarantine/reporting. Détail :
[`../studies/07_architecture_decisions/`](../studies/07_architecture_decisions/).

## Recommended Step 45E

**Step 45E = Lab Repo Skeleton (infrastructure, zéro stratégie)** — item B1 de
[`../studies/07_architecture_decisions/first_build_backlog.md`](../studies/07_architecture_decisions/first_build_backlog.md) :

- Créer les 8 packages (knowledge/data/features/research/validation/portfolio/
  execution_quarantine/reporting), vides de logique métier.
- Packaging avec la stack data (pandas/polars + pyarrow + duckdb), environnement reproductible.
- **Lint d'imports** interdisant `research → execution_quarantine`/broker (la frontière dure,
  vérifiée par un test).
- `execution_quarantine` désactivé par défaut.
- **Acceptance criteria** : packages importables et vides ; test de frontière rouge si
  violation ; zéro dépendance réseau au chargement ; lock d'environnement.

Puis 45F (catalogue + registre), 46 (OHLCV), 47 (ALFRED/FRED), 48 (feature contract),
49 (backtest harness minimal). **Aucune hypothèse d'edge testée avant que B1-B6 soient verts.**

---

### Validation (garde-fous du step)

- [x] Aucun code exécutable créé — uniquement 11 markdown + 1 CSV.
- [x] Écritures limitées à `studies/07_architecture_decisions/` et `reports/step45D_*`.
- [x] Aucun fichier legacy déplacé/modifié ; aucune DB ouverte en écriture.
- [x] Aucun fetch réseau, aucun test, aucun daily-ops/paper-track/Alpaca/scheduler.
