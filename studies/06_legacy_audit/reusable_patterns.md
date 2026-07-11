# Reusable Patterns — what the legacy got right

_DRAFT_V1 — 2026-06-08 (Step 45C). Les patterns du legacy qu'on veut **conserver comme
idées** (pas forcément comme code). Pour chacun : pourquoi c'est utile, comment le
reconstruire proprement, et les pièges à éviter. Ce sont les « bonnes habitudes » payées
par 39 steps de discipline._

---

## P1. Garde-fous anti-exécution réelle (paper-only fortress)
- **Pourquoi** : empêche structurellement un ordre live accidentel. Legacy : `config.py`
  fait `SystemExit(2)` si `APCA_API_BASE_URL` ≠ paper (l.100-107) ; `alpaca_client` crash à
  la construction si URL non-paper (l.50-54) ; `enable_live()` lève `NotImplementedError` ;
  `DRY_RUN=true` par défaut.
- **Reconstruire** : « endpoint policy » centralisée — une seule fonction qui valide
  l'environnement d'exécution et refuse tout ce qui n'est pas paper, appelée au bootstrap ET
  à la construction du client. `LIVE` non implémenté tant que non explicitement décidé.
- **Pièges** : ne pas disperser le check ; un seul point de vérité. Ne jamais ajouter un
  chemin live « temporaire ».

## P2. Audit trail / run_id isolation
- **Pourquoi** : chaque écriture est tracée à une exécution datée ; permet de prouver
  qu'aucune table d'exécution n'a bougé (legacy : orders/positions/trade_signals = 0 sur 39
  steps, vérifié par compteurs de garde).
- **Reconstruire** : un `run_id` par invocation, FK sur toutes les tables enfant ; snapshot
  des compteurs de tables « gardées » avant/après ; table `runs` = journal.
- **Pièges** : le run_id doit être posé au tout début ; ne pas oublier les chemins d'erreur.

## P3. Discipline no-lookahead
- **Pourquoi** : c'est la condition de validité de tout backtest. Legacy : `sweep_runner`
  filtre `bars < asof`, entre sur la **barre suivant** le filing ; `confirmation` calcule
  toutes les features `< asof` ; `resimulate` n'entre jamais sur la barre verte elle-même ;
  `shadow_monitor` applique l'allocation de t au rendement t→t+1 (dernière allocation sans
  rendement).
- **Reconstruire** : helpers `usable_bars(asof)` partout ; décision sur t, exécution sur t+1 ;
  filing_time, jamais event/period date ; tests no-lookahead par feature.
- **Pièges** : le lookahead se réintroduit insidieusement via une moyenne qui inclut la barre
  courante, ou une donnée macro non forward-fillée. Tester explicitement la frontière.

## P4. Report-driven workflow
- **Pourquoi** : chaque step produit un markdown lisible, diffable, archivable, avec verdict
  chiffré (les verdicts 15.4/17.4 étaient clairs et honnêtes).
- **Reconstruire** : renderer markdown unique et configurable (colonnes paramétrables) ;
  rapports versionnés ; un schéma de rapport par type (backtest, validation, monitoring).
- **Pièges** : ne pas laisser proliférer les rapports `stepNN` (116 fichiers !). Le rapport
  est une **sortie**, pas le système de gestion de projet → registre d'expériences à la place.

## P5. CLI testée à handlers fins
- **Pourquoi** : un point d'entrée unique, des handlers qui délèguent aux classes domaine
  (testables sans la CLI). Legacy : Click, handlers thin.
- **Reconstruire** : garder le 1-entrypoint + thin-handler, mais **découper** en groupes de
  commandes par couche (data / research / report) ; logique métier hors CLI.
- **Pièges** : le legacy a laissé `cli.py` grossir à 4552 lignes monolithiques. Imposer une
  limite et des sous-modules.

## P6. Data freshness checks
- **Pourquoi** : refuser de décider sur des données périmées. Legacy : staleness ≤ 2 weekdays,
  classif FRESH/PENDING/STALE, et la règle dure **cache-bars AVANT shadow** (sinon l'allocation
  se fige sur un asof périmé — leçon `feedback-shadow-cachebars-order`).
- **Reconstruire** : une couche « freshness » centralisée (seuils par série, selon le lag de
  publication réel : DGS10 ~1j, USD ~10j, HY ~3j) ; ordonnancement explicite des dépendances
  (ingest → features → décision).
- **Pièges** : seuils hardcodés et dupliqués (legacy : 2 weekdays répété dans 4 modules) →
  centraliser dans une config.

## P7. Concept de drift (cible vs réel)
- **Pourquoi** : comparer la décision de recherche (allocation cible shadow) à la réalité
  (position broker) — cœur de la phase « shadow avant paper ». Legacy : `drift_monitor`
  classe IN_SYNC/DRIFT/BLOCKED.
- **Reconstruire** : garder le **concept** et le pattern snapshot+classifier ; remplacer
  l'univers QQQ/GLD ; ne pas forcément garder l'implémentation Alpaca-spécifique.
- **Pièges** : si le broker est injoignable, le drift step échoue — prévoir un skip propre.

## P8. Provenance des sources / no-fabrication
- **Pourquoi** : ne jamais inventer de donnée. Legacy : flag `provenance` real/synthetic sur
  les barres ; `opportunity_intel` marque 9 sources externes MISSING avec raison, sans jamais
  les remplir ; `macro_data` skippe les « . » de FRED au lieu de fabriquer.
- **Reconstruire** : chaque donnée trace (source, fetch_time, transformation) ; une donnée
  absente est MISSING explicite, jamais forward-fillée silencieusement au-delà du raisonnable.
- **Pièges** : le forward-fill est légitime pour aligner des fréquences, dangereux s'il masque
  une donnée réellement manquante. Distinguer les deux.

## P9. Labels de verdict / gates
- **Pourquoi** : un vocabulaire de décision explicite et auditable. Legacy :
  KEEP_VALIDATED/KILL_WF/PAPER_CANDIDATE/WATCH_ONLY/REJECTED, reclassés au cost stress.
- **Reconstruire** : mapper sur les gates du nouveau lab (IDEA→…→CAPITAL_CANDIDATE/RETIRED, cf
  [`../03_research_protocol/edge_validation_gates.md`](../03_research_protocol/edge_validation_gates.md)) ;
  seuils paramétrables et centralisés.
- **Pièges** : legacy avait les seuils dupliqués dans plusieurs fichiers (DRY violation) →
  une seule source de vérité.

## P10. Compteurs de garde (guard counters)
- **Pourquoi** : preuve mécanique qu'une opération n'a pas touché ce qu'elle ne devait pas
  (legacy : orders/positions/trade_signals/paper_track_audit comptés avant/après chaque run).
- **Reconstruire** : introspection des tables « gardées » autour de toute opération research ;
  alerte si un compteur bouge.
- **Pièges** : c'est un filet, pas une garantie — coupler avec la séparation architecturale (P1).

## P11. Modes dry-run / fetch explicites
- **Pourquoi** : par défaut on ne touche rien. Legacy : research read-only par défaut,
  `--apply` pour persister, `--fetch` pour aller au réseau (sinon cache only).
- **Reconstruire** : tout effet de bord (write DB, réseau, ordre) derrière un flag explicite,
  jamais par défaut. Read-only = défaut.
- **Pièges** : ne pas multiplier les flags ambigus ; convention claire et uniforme.

## P12. GO humain pour l'exécution + séparation research/execution
- **Pourquoi** : aucune promotion automatique vers le capital. Legacy : paper-track jamais
  appelé par daily-ops, seulement sur GO Damien explicite.
- **Reconstruire** : la recherche ne peut pas déclencher d'exécution ; le passage de gate
  SHADOW→PAPER→CAPITAL exige une décision humaine tracée.
- **Pièges** : la commodité pousse à « juste automatiser ce dernier pas ». Ne pas céder.

## P13. Chaîne de validators découplée (guard-rail chain)
- **Pourquoi** : `paper_track` valide en chaîne (whitelist → cap $100k → univers → fraîcheur →
  pas d'ordre ouvert), chaque validator renvoie une **raison** ; la décision est composée hors
  des validators.
- **Reconstruire** : des validators purs `(...)->Optional[raison]`, composés par l'appelant ;
  réutilisable pour tout gate d'exécution.
- **Pièges** : garder les validators sans effet de bord ; la composition (et l'action) ailleurs.

---

## Pattern « idempotent upsert »
- **Pourquoi** : re-rejouer un run sans dupliquer (legacy : UPSERT par clé naturelle, ex.
  (strategy_id, asof_date)). Permet la ré-exécution sûre.
- **Reconstruire** : clés naturelles + upsert ; partitions immuables côté data lake.
- **Pièges** : l'idempotence masque la non-progression (legacy : sans cache-bars frais,
  l'upsert réécrit le même jour → table qui grossit sans avancer). Coupler avec P6.

## Synthèse
Le legacy a payé cher (39 steps) une **culture de discipline** : no-lookahead, garde-fous,
audit, provenance, read-only par défaut, GO humain. **Ce sont ces patterns, pas le code
whale, qui sont le vrai héritage.** Le nouveau lab doit les reconstruire proprement (avec une
config centralisée pour les seuils, et une vraie stack data) plutôt que copier l'implémentation.
