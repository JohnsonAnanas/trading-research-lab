# Feature Calculators v0 (synthetic series only)

_Step 50. Calculateurs PIT déterministes sur **séries synthétiques uniquement**. Chaque fonction
ne lit que les points **visibles à `asof_date`** (`known_at <= asof`), exclut la barre courante
quand pertinent, lève une exception claire sur historique insuffisant. **Aucun pandas, aucune
donnée réelle, aucun réseau.**_

## Où

- `src/trading_lab/features/time_series.py` — `TimeSeriesPoint`, `SyntheticTimeSeries`,
  `make_synthetic_series`, `sort_points_by_date`, `asof_points`, `assert_known_at_available`.
- `src/trading_lab/features/calculators.py` — les 9 calculateurs + `describe_calculator`.

Spéc machine : [`../../reports/step50_feature_calculator_spec.csv`](../../reports/step50_feature_calculator_spec.csv).

## Les 9 calculateurs

| Calculateur | Entrées | Barre courante | Sortie |
|---|---|---|---|
| `simple_return` | 1 série, lookback | utilisée (point final) | rendement simple |
| `log_return` | 1 série, lookback | utilisée | rendement log |
| `simple_moving_average` | 1 série, window | **exclue** | niveau |
| `price_above_sma` | 1 série, window | SMA exclut la courante | bool |
| `change_over_window` | 1 série, lookback | utilisée | variation absolue |
| `spread` | 2 séries | dernier visible de chaque | différence |
| `ratio` | 2 séries | dernier visible de chaque | ratio |
| `zscore` | 1 série, window | **exclue** (mean/std) | z-score |
| `realized_volatility` | 1 série, window | endpoint des returns | vol annualisée |

## Règles PIT

- **`asof_points`** filtre sur `known_at <= asof_date` → aucune fonction ne lit un point du futur.
- **Barre courante exclue** pour moyennes/zscore (pas de regard sur la barre décidée) ; les
  rendements l'utilisent légitimement comme **point final** (la clôture est connue à `asof`).
- **Historique insuffisant** → `InsufficientHistoryError` (jamais de résultat silencieux faux).
- **Déterministe**, stdlib (`math`, `statistics`).
- `lookback_days`/`window_days` comptent des **points de série** (séries synthétiques
  daily-consécutives).

## Politique barre courante (anti-lookahead)

`CURRENT_BAR_POLICY` mappe chaque calculateur à `should_exclude_current_bar`. `describe_calculator`
en produit la métadonnée, consommée par `detect_current_bar_leakage`
([Step 51](../../reports/step51_no_lookahead_validation_report.md)) pour détecter une fuite de
barre courante.

## Hors scope

Aucun calcul sur données réelles, aucune ingestion, aucune feature persistée. Ces calculateurs
servent à **valider le contrat PIT** et alimentent le run de recherche synthétique (Step 52).
