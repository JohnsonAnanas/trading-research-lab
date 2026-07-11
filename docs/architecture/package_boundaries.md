# Package Boundaries

_Step 45E. Comment les packages de `src/trading_lab/` se dépendent — et surtout ce qu'ils
n'ont **pas** le droit d'importer. Ces règles matérialisent l'ADR-0004
([`studies/07_architecture_decisions/adr_0004_research_execution_boundary.md`](../../studies/07_architecture_decisions/adr_0004_research_execution_boundary.md))
sous forme **vérifiable par machine** (`tools/check_import_boundaries.py`)._

> **Step 45E ne contient AUCUNE stratégie, AUCUNE donnée, AUCUN backtest, AUCUNE exécution.**
> Tous les packages sont des coquilles vides. Seules existent la structure et ses frontières.

## Les packages

| Package | Rôle | Peut importer | Ne doit PAS importer |
|---|---|---|---|
| **knowledge** | Doctrine, études, taxonomies, concepts financiers. | (rien de runtime) | tout autre package runtime |
| **data** | Futurs loaders, catalogue, couches raw/staged/curated (point-in-time). | — | `research`, `execution_quarantine` |
| **features** | Futurs contrats de features PIT (versionnées, no-lookahead). | `data` | `research`, `execution_quarantine` |
| **research** | Hypothèses, expérimentation, backtests. | `data`, `features`, `validation`, `portfolio` | **`execution_quarantine`**, `alpaca`, `broker`, `order_manager`, `paper_track` |
| **validation** | Gates, métriques, robustness checks. | research outputs | `execution_quarantine` |
| **portfolio** | Construction de portefeuille **théorique** (poids cibles). | `validation` | broker, `execution_quarantine` |
| **reporting** | Rendus markdown/csv/json (lecture seule). | toutes (lecture) | déclencher réseau / exécution |
| **execution_quarantine** | Package **isolé, désactivé par défaut**. Aucun broker. | (config) | **doit être importé par personne dans `research`** |

## Imports autorisés / interdits (le sens du flux)

```
knowledge        (autonome)
data       ─▶ features ─▶ research ─▶ validation ─▶ portfolio
                                                        │
                                          ┌─────────────┘ (poids cibles)
reporting (lit tout)                      ▼
                              execution_quarantine   ← DISABLED, GO humain only
```

**Règle dure :** `research`, `features`, `data`, `validation`, `portfolio` ne peuvent
**jamais** importer `execution_quarantine`. `research` ne peut pas non plus importer un
module broker (`alpaca`, `broker`, `order_manager`, `paper_track`). Une violation est un
**bug d'architecture**, détecté statiquement.

## Pourquoi l'exécution est en quarantaine

Le projet legacy mélangeait recherche et exécution (le `paper_trader` appelait le moteur de
signal inline). Ici, l'exécution :

- vit dans un **package isolé** (`execution_quarantine`) ;
- est **désactivée par défaut** (`disabled.EXECUTION_ENABLED is False`, `EXECUTION_STATUS ==
  "DISABLED"`) ;
- ne contient **aucun broker**, aucun chemin réseau vers une place ;
- n'est **importable par aucun code de recherche** (frontière vérifiée).

Atteindre l'exécution (même paper) sera une décision future, explicitement gated et validée
par un GO humain (cf ADR-0004). Elle n'existe pas encore.

## Le garde-fou (machine-checked)

`tools/check_import_boundaries.py` parse `src/trading_lab/**/*.py` avec `ast` (analyse
statique pure — aucun code importé/exécuté, aucun réseau) et retourne exit 1 sur violation.

```bash
python tools/check_import_boundaries.py src                              # doit passer (exit 0)
python tools/check_import_boundaries.py tests/fixtures/import_boundary_bad  # doit échouer (exit 1)
```

La fixture `tests/fixtures/import_boundary_bad/` contient un module `research/bad_import.py`
qui importe `execution_quarantine` **exprès** : le test `tests/test_import_boundaries.py`
vérifie que le checker le **rejette**. C'est le point de contrôle décisif du Step 45E :
la frontière est structurelle, pas une promesse.
