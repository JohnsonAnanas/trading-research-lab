# Feature Store v0

_Step 48. Le **squelette** du feature store du Trading Lab : contrats, validation anti-lookahead,
registre en mémoire et **définitions** des features nécessaires au futur Market Regime Monitor.
**Aucun calcul sur données réelles, aucun fetch, aucune stratégie, aucun backtest.** On pose la
charpente PIT ; l'interprétation du marché viendra plus tard._

## Trois objets distincts

| Objet | Question | Dataclass | Mutable |
|---|---|---|---|
| **Feature definition** | *Qu'est-ce que* la feature ? (contrat, PIT, failure modes) | `FeatureDefinition` | non (frozen) |
| **Feature value** | *Une observation* point-in-time de la feature | `FeatureValue` | oui (hash après init) |
| **Feature set** | *Un ensemble versionné* de définitions | `FeatureSetDefinition` | oui |

Une **définition ne calcule rien**. Elle déclare : `family`, `input_datasets`, `output_type`,
`frequency`, `lookback_days`, statut PIT (`point_in_time_safe`, `revision_sensitive`,
`allowed_lag_days`), `formula_description` (texte), `failure_modes`, `version`, `status`.

## PIT / known_at (la règle d'or)

Cf [`../../studies/07_architecture_decisions/time_semantics_and_lookahead.md`](../../studies/07_architecture_decisions/time_semantics_and_lookahead.md)
et l'ADR-0001. Toute `FeatureValue` porte :

- **`event_time`** — quand le fait s'est produit (clôture de barre, fin de période) ;
- **`known_at`** — quand il est devenu **connaissable** (le temps qui compte pour décider) ;
- **`asof_date`** — la date de référence décrite par la valeur ;
- **`source_snapshot_id`** — la lignée (de quel snapshot 46B la valeur dérive).

Invariants imposés par `validation.py` :

- `feature_id` non vide, snake_case ; `version` non vide ; `input_datasets`/`failure_modes` non vides.
- **`requires_known_at` obligatoire** pour toute feature `approved`.
- **`point_in_time_safe=False` ne peut pas être `approved`.**
- **`known_at >= event_time`** ; **`asof_date <= known_at` (date)** sauf exception documentée
  (`metadata["asof_after_known_at_ok"]`).
- Une feature value **doit référencer** un `source_snapshot_id`.
- `revision_sensitive=True` exige `allowed_lag_days` **ou** un `vintage_note` (→ source ALFRED).
- Un `feature_set` ne peut référencer que des `feature_id` connus du registre.
- Hashes **déterministes** (`compute_feature_definition_hash`, `compute_feature_value_hash`).

## Aucun calcul sur données réelles (encore)

Step 48 **ne calcule aucune feature**. `definitions.py` ne contient que des **définitions**
statiques ; `synthetic.py` fabrique des `FeatureValue` **factices** (snapshot
`snap_synthetic_test`) pour exercer les contrats. Aucune barre réelle, aucune série macro,
aucun réseau. Le vrai calcul (et le classifieur de régime) sont **explicitement hors scope**
(cf `not_implemented_yet` dans `reports/step48_feature_requirements.json`).

## Familles de features (12 déclarées)

`price_trend, volatility, credit, rates, liquidity, inflation, breadth, leadership,
positioning, macro_growth, risk_appetite, data_quality`. En v0, **10** sont peuplées (28
définitions) ; `positioning` (13F/flows, P4) et `macro_growth` (nowcasts via vintages ALFRED)
sont **déclarées mais vides** pour l'instant.

## Registre (en mémoire pour l'instant)

`FeatureRegistry` (in-memory) : `register_definition` (idempotent ; rejette un même `feature_id`
avec un contenu différent), `get_definition`, `list_by_family`, `list_approved`,
`register_feature_set`, `get_feature_set`. `build_default_registry()` charge les 28 définitions
+ le feature set `fs_regime_monitor_v0`.

## Connexion future au registre 45F

Le registre SQLite 45F ([`../architecture/experiment_registry.md`](../architecture/experiment_registry.md))
a déjà une table **`feature_set`** (`UNIQUE(name, version)`, `definition_hash`). Plus tard, le
`FeatureSetDefinition` v0 sera persisté via `RegistryStore.upsert_feature_set(...)` (le
`definition_hash` calculé ici sert d'ancrage de lignée), et chaque `experiment` référencera un
`feature_set_id` + un `dataset_snapshot_id` — fermant la boucle de reproductibilité. v0 reste
**en mémoire** : aucune DB committée.

## Tests (offline, stdlib only)

- `test_feature_contracts.py` — définition valide/invalide, PIT, known_at, hashes déterministes.
- `test_feature_registry.py` — register/get/list, conflit rejeté, feature set ids connus/inconnus,
  set régime ≥ 20 features.
- `test_feature_validation.py` — les 28 définitions valident, chaque approved exige known_at,
  values synthétiques valides.
- `test_market_regime_feature_requirements.py` — matrice CSV + JSON cohérents avec les définitions.

## Prochain (Step 49)

**Market Regime Monitor design-only / synthetic-only** : classifieur **read-only** sur
`FeatureValue` synthétiques, définition des états et transitions, tests de logique sur scénarios
synthétiques. **Aucun vrai calcul depuis le marché.** ⚠️ Step 48 ne doit pas devenir un
indicateur de marché déguisé : il définit les features et les exigences de données, il
n'interprète pas encore le marché réel.
