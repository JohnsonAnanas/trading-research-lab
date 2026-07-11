# Corporate Actions & Total-Return Design

_DRAFT_V1 — 2026-06-08. Comment le lab reconstruit, de façon PIT-correcte, les séries raw /
split-adjusted / dividend-adjusted / total-return — et les pièges à éviter. Aligné sur
[`../07_architecture_decisions/adr_0001_point_in_time_data_model.md`](../07_architecture_decisions/adr_0001_point_in_time_data_model.md)._

## Règle d'or

> En recherche sérieuse, le **total-return** doit être **reconstruit depuis le raw OHLCV +
> les corporate actions**, OU explicitement marqué `adjustment_method = "provider_adjusted"`
> avec le **risque documenté**. On ne traite **jamais** une colonne « adjusted close » opaque
> comme une vérité point-in-time.

Pourquoi : un « adjusted close » provider (Yahoo en tête) est **back-adjusted** — recalculé
sur tout l'historique à chaque nouveau dividende/split. Il **change rétroactivement** et n'a
donc **pas de `known_at`** : l'utiliser en backtest, c'est injecter du futur.

## Les quatre niveaux de série

```
raw OHLCV (immuable)
   │  × facteur de split cumulé (≤ known_at)
   ▼
split-adjusted
   │  + réinvestissement des dividendes cash (à l'ex-date)
   ▼
dividend-adjusted / TOTAL-RETURN  ← série versionnée (feature_version), référence un snapshot
```

### 1. Raw OHLCV
Le prix tel qu'imprimé, jamais réécrit. `event_time` = date de clôture, `known_at` = clôture
+ délai de disponibilité. Stocké immuable (cf [`p1_ohlcv_data_contract.md`](p1_ohlcv_data_contract.md), `daily_ohlcv_raw`).

### 2. Split-adjusted
On applique le **facteur de split cumulé** aux prix (÷) et aux volumes (×), en ne tenant
compte que des splits dont `known_at ≤ t`. Un split 2:1 d'ex-date D : avant D les prix
historiques sont divisés par 2. Stocké comme **vue dérivée**, pas en écrasant le raw.

### 3. Dividend-adjusted / Total-return
On réinvestit chaque dividende cash à l'**ex-date** (convention : au close de l'ex-date, ou
au prochain open — à figer et documenter). Construction d'un **indice de return** :

```
return_1d(t) = (close_split_adj(t) + dividend_cash(t)) / close_split_adj(t-1) − 1
total_return_close(t) = total_return_close(t-1) × (1 + return_1d(t))
```

`adjustment_method` enregistre la convention exacte (ex. `reconstructed_exdate_close`).

## Pièges (et parade)

| Piège | Description | Parade |
|---|---|---|
| **Adjusted close opaque** | Série back-adjusted qui change rétroactivement → non PIT. | Reconstruire depuis raw + actions ; sinon tag `provider_adjusted` + caveat. |
| **Double adjustment** | Appliquer un split/dividende sur une série **déjà** ajustée → double comptage. | Toujours partir du **raw** ; ne jamais ajuster une série ajustée. |
| **Ex-date vs announce-date** | L'effet prix est à l'**ex_date** ; l'info est connue à l'**announce_date**. | `known_at = announce_date`, application à `ex_date`. Ne pas confondre. |
| **Symbol changes** | Un ticker change (rebranding, fusion) → série coupée ou mélangée. | Lier au **`instrument_id`** stable, pas au ticker (cf canonical_entity_model). |
| **Delistings** | Un titre disparaît → s'il sort du dataset, biais de survie ; sans delisting return, perf faussée. | Univers **survivorship-free** ; capter le **delisting return** ; sinon étiqueter le dataset. |
| **Record/payable vs ex** | Confondre record_date/payable_date avec ex_date pour le timing du return. | L'ajustement de return se fait à l'**ex_date** ; record/payable stockés pour info. |
| **Devise** | Mélanger des prix en devises différentes. | Stocker `currency` ; convertir explicitement si besoin (avec known_at du FX). |

## Décision de design

1. **Stocker séparément** : `daily_ohlcv_raw` (immuable) + `corporate_action`
   (splits + dividendes, avec announce_date/ex_date). Jamais un seul « close ajusté » fourni.
2. **Calculer** `daily_total_return` comme **série dérivée versionnée** (`feature_version`,
   `adjustment_method`, `source_snapshot_id`) → reproductible et auditable (lineage).
3. **Si** on doit utiliser l'ajusté d'un provider (faute de raw+actions), le marquer
   `adjustment_method = "provider_adjusted"` et **flaguer le risque PIT** dans les métadonnées
   du `dataset_snapshot`.
4. **Tester** l'invariant : un total-return recalculé ne doit pas changer quand on ajoute des
   actions `known_at > t` (immunité au futur — cf tests conceptuels de
   [`../07_architecture_decisions/time_semantics_and_lookahead.md`](../07_architecture_decisions/time_semantics_and_lookahead.md)).

## Conséquence sur le choix provider

Cette règle **favorise** les providers qui exposent **raw + dividendes + splits séparés**
(Tiingo, Norgate, EODHD, Polygon) et **dévalorise** ceux qui n'offrent qu'un « adjusted
close » opaque (Yahoo). C'est un critère central de [`ohlcv_provider_decision.md`](ohlcv_provider_decision.md).
