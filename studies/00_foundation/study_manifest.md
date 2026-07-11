# Study Manifest — Trading Lab Foundations

_Index de toutes les études de fondation (Step 45B, 2026-06-08). Une ligne par
document. Statut : `DRAFT_V1` = première rédaction, à challenger et enrichir._

## Convention

- Les études sont des documents de **pensée**, versionnés en markdown. Pas de code.
- Chaque étude doit pouvoir être lue seule mais renvoie aux autres via liens relatifs.
- On préfère un document court et juste à un document long et flou.

## 00_foundation — pourquoi et comment

| fichier | rôle | statut |
|---|---|---|
| `trading_lab_vision.md` | Ambition, ce que c'est / n'est pas, questions fondamentales, définition du succès | DRAFT_V1 |
| `research_principles.md` | Les règles non négociables de la recherche (hypothèse d'abord, pas de lookahead, etc.) | DRAFT_V1 |
| `project_transition.md` | Journal du Step 45A : ce qui a été gelé/déplacé du legacy | DONE |
| `study_manifest.md` | Ce fichier — index | LIVING |

## 01_market_knowledge — ce qu'on doit comprendre

| fichier | rôle | statut |
|---|---|---|
| `asset_classes_map.md` | Familles d'actifs et familles d'opportunités, pourquoi elles comptent | DRAFT_V1 |
| `instruments.md` | Par instrument : ce que c'est, ce qui bouge son prix, liquidité, risques, données, expression d'une thèse | DRAFT_V1 |
| `market_mechanics.md` | Notions de base : returns, vol, drawdown, beta, momentum, courbe des taux, VRP, reflexivity… | DRAFT_V1 |

## 02_data_map — ce dont on a besoin

| fichier | rôle | statut |
|---|---|---|
| `data_source_map.md` | Familles de données : utilité, fréquence, délai, coût, biais, difficulté, priorité | DRAFT_V1 |
| `data_priority_matrix.csv` | Même info, tabulée et triable, avec `priority` et `next_action` | DRAFT_V1 |

## 03_research_protocol — comment on teste

| fichier | rôle | statut |
|---|---|---|
| `hypothesis_protocol.md` | Le cycle observation → thèse → test → promotion + template d'hypothèse | DRAFT_V1 |
| `backtest_standards.md` | Les règles dures du backtest (no lookahead, survivorship, coûts, walk-forward…) | DRAFT_V1 |
| `edge_validation_gates.md` | Les niveaux IDEA → … → CAPITAL_CANDIDATE / RETIRED, critères d'entrée/sortie | DRAFT_V1 |

## 04_infrastructure_design — ce qu'il faudra plus tard

| fichier | rôle | statut |
|---|---|---|
| `lab_architecture_questions.md` | Questions à trancher AVANT de coder (DB, point-in-time, versioning…) | DRAFT_V1 |
| `future_system_blueprint.md` | Architecture conceptuelle en couches (knowledge → … → reporting) | DRAFT_V1 |

## 05_experiment_backlog — quoi explorer, quoi éviter

| fichier | rôle | statut |
|---|---|---|
| `research_axes_backlog.md` | Axes de recherche priorisés, premier test possible, risques | DRAFT_V1 |
| `legacy_lessons_from_whale_trader.md` | Ce qu'on garde / ce qu'on ne refait plus, chiffré | DRAFT_V1 |

## reports/

| fichier | rôle |
|---|---|
| `step45B_foundation_studies_summary.md` | Synthèse du Step 45B et reco Step 45C |

## Prochaine révision attendue

- Step 45C (proposé) : **Legacy Code Salvage Audit** — décider froidement ce qu'on
  récupère du legacy et ce qu'on abandonne. Mettra à jour
  `legacy_lessons_from_whale_trader.md` et alimentera `future_system_blueprint.md`.
