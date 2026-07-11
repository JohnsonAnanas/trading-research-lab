# Step 51 — No-Lookahead Validation Report

_Harnais `src/trading_lab/validation/no_lookahead.py`. Détecte les fuites temporelles
classiques sur les `FeatureValue` et les `SyntheticTimeSeries`. **Synthétique uniquement, aucun
réseau, aucune donnée réelle.**_

## Violations testées (avec violations délibérées)

| # | violation_type | Déclencheur | Testé dans |
|---|---|---|---|
| 1 | `known_at_after_asof` | un `known_at` postérieur à `asof_date` (donnée pas encore connue) | `test_no_lookahead_validation.py` |
| 2 | `event_time_after_asof` | un `event_time` postérieur à `asof_date` (fait futur) | idem |
| 3 | `known_at_before_event_time` | `known_at < event_time` (connu avant l'événement) | idem |
| 4 | `missing_source_snapshot_id` | valeur/point sans lignée vers un snapshot | idem |
| 5 | `current_bar_leakage` | un calculateur qui *doit* exclure la barre courante l'inclut | idem |

Plus `unparseable_time` (garde-fou si un horodatage n'est pas ISO).

## Ce qui est empêché

- **Décider avec une donnée du futur** : `validate_feature_values_no_lookahead` /
  `validate_series_no_lookahead` rejettent tout `known_at`/`event_time > asof`.
- **Indicateurs qui regardent la barre de décision** : `detect_current_bar_leakage` compare la
  politique attendue (`should_exclude_current_bar`) au comportement déclaré ; les moyennes/zscore
  excluent la barre courante, les rendements l'utilisent légitimement comme point final.
- **Absence de lignée** : toute valeur doit référencer un `source_snapshot_id`.
- **Incohérence temporelle** : `known_at >= event_time` imposé.
- `assert_no_lookahead(values, asof)` lève `LookaheadError` (échec dur) pour brancher le contrôle
  dans un run de recherche (Step 52).

## Limites restantes (v0)

- Le check current-bar est **déclaratif** (basé sur les métadonnées du calculateur), pas une
  introspection du code : il attrape une politique fausse, pas une implémentation qui mentirait
  sur sa métadonnée.
- Pas encore de **test ASOF-monotonie** ni **vintage** automatisé (cf
  `studies/07_architecture_decisions/time_semantics_and_lookahead.md` § tests conceptuels) :
  prévus quand de vraies séries révisables (ALFRED) entreront.
- Les séries synthétiques sont **daily-consécutives** ; le harnais ne modélise pas encore les
  calendriers de marché / fuseaux.
- Aucune donnée réelle n'est validée ici : c'est un **harnais**, pas une preuve sur le marché.
