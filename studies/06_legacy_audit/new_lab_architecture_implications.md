# New Lab Architecture Implications (from the legacy audit)

_DRAFT_V1 — 2026-06-08 (Step 45C). Ce que l'audit legacy nous apprend pour l'architecture
du nouveau lab. Répond aux questions structurantes et conclut sur des décisions proposées
pour le Step 45D. À lire avec [`../04_infrastructure_design/future_system_blueprint.md`](../04_infrastructure_design/future_system_blueprint.md)
et [`../04_infrastructure_design/lab_architecture_questions.md`](../04_infrastructure_design/lab_architecture_questions.md)._

## Que nous apprend le legacy ?

Le legacy est **techniquement propre mais architecturalement plat** : tout vit dans un
package, un `cli.py` de 4552 lignes orchestre tout, ~10 DB SQLite par phase, et la
séparation des préoccupations tient par **discipline** plutôt que par **structure**. Les
patterns sont excellents (no-lookahead, garde-fous, audit) ; ce qui manque, c'est
l'**ossature** qui les rend non négociables. Trois enseignements :

1. **La discipline doit devenir structurelle.** No-lookahead, no-fabrication,
   research≠execution : aujourd'hui respectés par convention, demain garantis par
   l'architecture (couches, frontières dures, types).
2. **Le point-in-time est la fondation manquante.** Seuls les prix sont PIT. Toute ambition
   data (fundamentals, estimates, révisions) exige une couche PIT généralisée.
3. **La gestion par fichiers `stepNN` ne passe pas à l'échelle.** Il faut un registre
   d'expériences requêtable, pas 116 rapports datés.

## Quelles couches séparer ?

Les 10 couches du blueprint, avec une **frontière dure** entre monitoring (8) et execution (9) :

```
knowledge → data → feature → thesis → experiment → backtest → validation → monitoring ║ execution → reporting
                                                                            (mur dur) ║ (paper, GO humain)
```

- La couche **research** (data→monitoring) n'importe **aucun broker**.
- La couche **execution** est physiquement isolée (package séparé, dépendances séparées),
  derrière la forteresse paper-only et un GO humain.
- `reporting` est transverse (lit toutes les couches, n'écrit que des rapports).

## Quel stockage ?

Le legacy a montré les **limites du tout-SQLite-par-phase** (fragmentation, whale-shaped,
pur Python). Cible probable (à confirmer en 45D) :
- **Parquet** (immutable, daté) pour les séries temporelles & features volumineuses, via
  **pandas/polars + pyarrow** (absents du legacy).
- **Catalogue léger** (SQLite/duckdb) pour métadonnées, provenance, registre d'expériences.
- Conserver les **patterns** legacy : `run_id` isolation, **idempotent upsert**, colonne
  **provenance**, cursor context manager.
- Modèle **bitemporel** (`valid_time` + `knowledge_time`) sur fundamentals/macro/estimates.

## Comment éviter la prolifération de scripts/reports ?

- **Un seul entrypoint** (pas de scripts one-shot non versionnés, pas de `.bat` scheduler).
- **Registre d'expériences** au lieu de `stepNN_*.md/json/csv` (cause des 116 rapports).
- **Renderer de rapport unique** et configurable, branché sur le registre.
- Limite de taille par module + structure de packages imposée (le legacy a laissé `cli.py`
  atteindre 4552 lignes).

## Comment gérer les expériences ?

Registre (id, thèse, **données@version**, params, résultats, **gate**, lineage). Chaque
expérience est rejouable (données figées par version) et requêtable (« toutes les hypothèses
sur l'axe macro arrivées au gate ROBUSTNESS »). Récupère le socle d'audit `runs`/run_id du
legacy ; remplace la convention `stepNN`. Réutilise les **labels de verdict** du legacy
mappés sur les gates du nouveau lab.

## Comment versionner données et features ?

- **Données** : partitions immuables datées + hash de contenu ; un backtest référence une
  **version exacte** de données (reproductibilité). Bitemporel pour le PIT.
- **Features** : chaque feature porte définition + version + **lineage** (donnée@version →
  feature). Le legacy calculait des features no-lookahead correctes mais sans versioning —
  on garde la logique, on ajoute la version.

## Comment empêcher research → execution accidentel ?

C'est le risque R3. Défense en profondeur, en gardant le meilleur du legacy :
1. **Frontière structurelle** : la couche research n'a pas de dépendance broker (pas d'import).
2. **Forteresse paper-only** (legacy P1) : crash si endpoint ≠ paper, `LIVE` non implémenté,
   `DRY_RUN` par défaut.
3. **Chaîne de validators** (legacy `paper_track`) : whitelist + cap + univers + fraîcheur +
   pas d'ordre ouvert, chacun renvoyant une raison.
4. **GO humain** explicite et tracé pour chaque passage de gate vers le capital.
5. **Compteurs de garde** : alerte si une opération research touche une table d'exécution.

## Comment intégrer une knowledge base ?

`studies/` **est** la knowledge layer (vision, principes, market knowledge, data map,
protocoles, et cet audit). Le lien manquant : **relier chaque expérience à une thèse** du
backlog et à la connaissance qui la motive (lineage thèse → expérience → résultat → gate).
Le legacy avait des docs riches mais déconnectés du code ; le nouveau lab tisse le lien.

## Comment rendre le système auditable ?

Lineage de bout en bout : **décision → signal → feature@version → donnée@version → source**.
Chaque artefact porte run_id + provenance. On garde les **compteurs de garde** et l'**audit
trail** du legacy, on ajoute le lineage data/feature qui lui manquait. Objectif : pouvoir
répondre « d'où vient ce chiffre ? » pour n'importe quel résultat.

---

## Décisions proposées pour le Step 45D

> Toujours **no-code** jusqu'à ce que ces décisions soient tranchées. 45D = première
> décision d'architecture + premier socle de données, pas un sprint de stratégie.

1. **Trancher le point-in-time (R1)** — adopter un modèle bitemporel ; règle : toute donnée
   entre avec `as_of`/`knowledge_time` ou n'entre pas. *La décision n°1, tout en dépend.*
2. **Trancher le stockage** — parquet (séries/features) + catalogue duckdb/SQLite (métadonnées/
   registre) ; adopter pandas/polars + pyarrow. Conserver run_id/idempotent-upsert/provenance.
3. **Construire le registre d'expériences** — remplace `stepNN` ; socle d'audit `runs` réutilisé.
4. **Poser la frontière research/execution** — packages séparés, forteresse paper-only +
   validators récupérés du legacy.
5. **Salvager le premier noyau réutilisable** (cf [`refactor_candidates.md`](refactor_candidates.md)
   vague 1) : moteur backtest no-lookahead (RC3), ingestion FRED (RC2), data ingestion PIT
   (RC1), gates (RC4) — adaptés, découplés, sur stack data.
6. **Démarrer le socle données P1** : OHLCV (survivorship-free) + FRED (ALFRED vintages),
   derrière la nouvelle couche data, sans aucune stratégie.

Après 45D : on aura une fondation data + un moteur de test fiables, sur lesquels la première
**vraie hypothèse** (cf [`../05_experiment_backlog/research_axes_backlog.md`](../05_experiment_backlog/research_axes_backlog.md),
axe macro/régime) pourra être testée selon le protocole — pas avant.
