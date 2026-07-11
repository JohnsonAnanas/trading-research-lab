# Step 67 Part D — Credit OAS Coverage Investigation

_Pourquoi les OAS crédit ALFRED (HY `BAMLH0A0HYM2`, IG `BAMLC0A0CM`) ne remontent qu'à
**2023-06-09** ? Investigation **sur données déjà fetchées, sans nouveau fetch, sans fallback,
sans fabrication.**_

## Constat (confirmé par les données Step 66)

| série | rows | obs min..max | realtime_start min..max | realtime_start == date ? |
|---|---|---|---|---|
| BAMLH0A0HYM2 (HY OAS) | 785 | 2023-06-09 .. 2026-06-05 | 2023-06-09 .. 2026-06-05 | **oui** |
| BAMLC0A0CM (IG OAS) | 784 | 2023-06-09 .. 2026-06-05 | 2023-06-09 .. 2026-06-05 | **oui** |
| WALCL (référence) | 336 | **2020-01-01** .. 2026-06-03 | 2020-01-02 .. 2026-06-04 | non |

Chaque ligne OAS a `realtime_start == date` et `realtime_end` = la fin demandée (2026-06-09),
le début étant **exactement 3 ans avant la fin** (2023-06-09).

## Conclusion

**Limite de rétention des vintages ALFRED pour les indices ICE BofA OAS (~3 ans).** Ce n'est
**pas** un bug de requête : WALCL (mêmes paramètres, `observation_start=2020-01-01`) remonte bien
à 2020. Les OAS sont des **niveaux d'indice non révisés** → une seule vintage par date ; en mode
vintage (plage realtime), l'API ne renvoie que la fenêtre archivée ~3 ans. (Cohérent avec la
note legacy « BAMLH0A0HYM2 public limité à ~3 ans ».)

## Raisons écartées

- **Mauvais series_id** : non — `BAMLH0A0HYM2` (HY OAS) et `BAMLC0A0CM` (IG OAS) sont corrects.
- **Notre requête** : non — `observation_start=2020-01-01` a bien donné 2020+ pour WALCL.

## Alternatives (sans fetch, sans fallback silencieux)

1. **FRED latest** `BAMLH0A0HYM2`/`BAMLC0A0CM` (fredgraph keyless) : historique complet **1996+**
   mais **NON-PIT** (niveaux révisés/restated, sans vintage). Utilisable **uniquement** comme
   série de **contexte étiquetée non-PIT**, **jamais** comme couche PIT, **jamais en substitution
   silencieuse**.
2. **HYG/TLT 63d relative** (déjà fetché Step 61) : proxy d'appétit pour le risque crédit, basé
   prix, **PIT-propre** (depuis les prix), 2020+. Disponible immédiatement.
3. **Données crédit payantes** (ICE direct) : hors périmètre.

## Décision

Garder la couche **PIT HY/IG OAS à ~3 ans** (2023-06-09+) pour l'instant ; pour un contexte
crédit plus long, utiliser le **proxy prix HYG/TLT** déjà disponible. **Ne pas** substituer
silencieusement les OAS FRED-latest. **Aucune donnée fabriquée.** Détail machine :
`step67_credit_oas_coverage.json`. Doc : `../docs/data/credit_oas_coverage_investigation.md`.
