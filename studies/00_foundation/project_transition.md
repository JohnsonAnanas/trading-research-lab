# Project Transition — Whale Trader (legacy) → Trading Lab

_Daté du 2026-06-08. Documente le Step 45A (isolation legacy) et le passage au nouveau
laboratoire. Aucune donnée supprimée, aucun code métier modifié._

## Pourquoi cette transition

Le projet Whale Trader a rempli son rôle d'apprentissage (détection/scoring de signaux
« whales », daily-ops, paper trading, opportunity radar, liquidity layer, puis pivot
ETF vol-target). Il **n'est plus le projet principal**. On repart sur une base propre
pour construire un vrai laboratoire de recherche, en capitalisant sur les leçons sans
traîner la dette technique ni les biais accumulés. Voir
[`../05_experiment_backlog/legacy_lessons_from_whale_trader.md`](../05_experiment_backlog/legacy_lessons_from_whale_trader.md).

## Ce qui a été déplacé (Step 45A)

Tout sur le volume `C:`, par **renommage atomique** (réversible, aucune copie, aucune
suppression).

| Source | Destination | Nature |
|---|---|---|
| `stocks/outputs/` | `stocks/legacy/whale_trader/` | Copie dev récente (juin 2026), `.git` + `.venv` + package `whale_trader/` + 116 reports + 55 docs |
| `C:\WhaleTrader` | `stocks/legacy/whale_trader_scheduled_copy/` | Copie séparée (mai 2026) qui tournait via Task Scheduler ; contient une vraie `whale_trader.db` (733 Ko) |
| `stocks/audit.jsonl` | `stocks/legacy/audit.jsonl` | Log de session Claude Code du build legacy (2,8 Mo) |
| `stocks/.audit-key` | `stocks/legacy/.audit-key` | Clé de signature de l'audit |
| `stocks/uploads/` | `stocks/legacy/uploads/` | Dossier vide |

Intégrité vérifiée après déplacement : `.git` présent, package importable
(`whale_trader/cli.py`), 116 reports, 55 docs, `whale_trader.db` présente dans la copie
scheduled.

## Découverte importante : deux copies du projet

Il existait **deux copies distinctes** du Whale Trader :

1. `stocks/outputs/` — la copie de développement, récente, où se faisait tout le travail
   des steps (jusqu'au step 28 : regime-lab, strategy-costs, drift-monitor).
2. `C:\WhaleTrader` — une copie plus ancienne (début mai), **placée volontairement à un
   chemin court** pour contourner la limite Windows MAX_PATH (le `.bat` documente le
   recours à `subst`). C'est **cette** copie que la tâche planifiée exécutait chaque nuit.

Les deux sont maintenant côte à côte dans `legacy/` pour consolidation.

## Tâche planifiée gelée

- Tâche : `WhaleTraderDaily` (Windows Task Scheduler).
- Déclencheur : lun-ven 22:00 (Europe/Paris), via
  `C:\Users\admin\Documents\WhaleTraderDaily.ps1` qui faisait `Set-Location C:\WhaleTrader`
  puis `ingest → score → signals → paper → report`.
- Dernier run avant gel : 2026-06-06, **échec (exit 0x1)**.
- **Action : désactivée** le 2026-06-08 (`Disable-ScheduledTask`). Non supprimée,
  réactivable. Conséquence assumée : l'observation shadow vol-target (QQQ/GLD/SPY)
  cesse d'accumuler des barres — cohérent avec le gel du projet.
- Le launcher `Documents\WhaleTraderDaily.ps1` pointe désormais vers un chemin déplacé ;
  il est **orphelin mais inoffensif** (tâche désactivée). Laissé en place (hors scope,
  rien supprimé).

## État de la racine après 45A

```
stocks/
  .claude/    (config Claude Code — inchangée)
  legacy/     (ancien projet gelé)
  reports/    (nouveau)
  studies/    (nouveau)
  README.md   (nouveau)
```

## Ce qu'on garde du legacy

Comme **source de lecture uniquement** : les rapports de step, les docs de design, la DB
d'historique, et surtout les verdicts (15.4, 16.4, 17.4, drift-monitor). Ils alimentent
les leçons et la carte des données. On ne relance rien.

## Garde-fous respectés

- [x] Aucune donnée supprimée (déplacements = renommages).
- [x] Aucun fichier legacy modifié ou supprimé.
- [x] Aucune DB modifiée.
- [x] Aucun daily-ops / paper-track / fetch lancé.
- [x] Aucun code exécutable créé (Step 45B = markdown + 1 CSV).
- [x] `.claude/` laissé à la racine.
