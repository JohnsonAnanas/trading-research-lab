# OHLCV Provider Decision

_DRAFT_V1 — 2026-06-08. Décision provider pour le socle OHLCV + corporate actions, en **deux
horizons**. Chiffres de coût/couverture = ordres de grandeur connus à 2026-01, **à
re-vérifier avant tout achat** (les conditions providers changent)._

## Résumé exécutif

Aucun provider ne gagne sur tous les axes. La tension fondamentale : **gratuit & facile**
(Stooq, Yahoo, Alpaca) ⟂ **survivorship-free & point-in-time** (Norgate, CRSP). Pour un lab
solo, la bonne réponse est **séquentielle, pas unique** :

1. **Démarrer MVP** sur instruments **liquides (ETF, indices, large-caps)** avec une source
   gratuite propre — le survivorship/délisting y est **moins critique** (les ETF phares ne
   disparaissent pas), à condition de l'**étiqueter explicitement** comme non
   survivorship-free.
2. **N'acheter un provider payant survivorship-free** que lorsqu'on attaque le **single-name
   equity** sérieux (cross-section, factor, événementiel) — là, le survivorship est
   disqualifiant (leçon 45C/legacy : l'univers « survivants » fabrique un faux edge long-only).

## Provider recommandé — MVP (gratuit / faible coût)

**Primaire : Stooq.** CSV daily propre et téléchargeable (parquet trivial), couverture US
equities/ETFs/indices/FX/commodities, historique correct. License : usage personnel/research
(redistribution restreinte). Limite : survivorship partiel, ajustements peu documentés →
**étiqueté NON survivorship-free**, et on **reconstruit** le total-return plutôt que de faire
confiance à un « adjusted » opaque.

**Upgrade peu cher : Tiingo** (~10-30 $/mo selon usage, free tier limité). Intérêt majeur :
fournit **dividendes (`divCash`) et splits (`splitFactor`) séparés** → total-return
**reconstructible** proprement (cf [`corporate_actions_and_total_return_design.md`](corporate_actions_and_total_return_design.md)).
Couverture EOD equities/ETFs + fundamentals/news. Survivorship limité.

**Cross-check seulement : Yahoo / yfinance.** Pratique, large, historique profond, mais
**API non officielle**, **adjusted close opaque** (re-calculé rétroactivement → **pas de
`known_at`, pas PIT**), survivorship biaisé, **ToS restrictives** (pas de redistribution).
→ utile pour vérifier un chiffre, **jamais** comme vérité PIT ni source primaire.

## Provider recommandé — Lab robuste (survivorship-free)

**Recommandé : Norgate Data.** Pour un lab solo, c'est le meilleur rapport
robustesse/coût (~quelques centaines $/an pour US stocks+ETFs) : **survivorship-free
(délisted inclus)**, **index membership point-in-time** (historique S&P, etc.), corporate
actions, plusieurs modes d'ajustement (none / capital / **total-return**), gestion des
changements de ticker. Contrainte : modèle **desktop** (app de mise à jour Windows + package
`norgatedata`), pas une API cloud pure — acceptable ici (poste Windows).

**Gold standard : CRSP** (survivorship-free, delisting returns, historique 1925+, PIT). Mais
**cher** et licence **académique/institutionnelle** (typiquement via WRDS d'une université).
→ **référence** si accès via affiliation, sinon hors budget.

**Alternatives cloud/API : EODHD** (délisted + corporate actions, raw+ajusté, coût modéré) et
**Polygon.io** (excellent API, intraday/temps réel, corporate actions, flat files S3 sur
tiers élevés) si on veut une API plutôt qu'une app desktop, ou de l'intraday plus tard.

## Providers rejetés comme source historique primaire

| Provider | Pourquoi rejeté comme primaire | Rôle résiduel |
|---|---|---|
| **Alpaca (historical bars, free/IEX)** | Feed **IEX ≈ 2-3 % du volume consolidé** (SIP = payant), historique peu profond, pas de délisted/survivorship. | **Exécution paper** plus tard (dans `execution_quarantine`), pas le socle historique. |
| **Yahoo / yfinance** | Adjusted close **opaque & rétroactif** (non PIT, pas de `known_at`), survivorship biaisé, API non officielle, **ToS** anti-redistribution. | Cross-check ponctuel uniquement. |
| **Nasdaq Data Link (free)** | Le dataset equity gratuit historique (**WIKI EOD**) est **discontinué (2018)** ; plus de OHLCV equity gratuit viable. Sharadar = payant. | Macro/alt éventuel, pas OHLCV equity. |
| **Bloomberg / Refinitiv** | Coût (terminal ~24 k$/an) et licence **irréalistes** pour le lab. | Référence institutionnelle seulement. |
| **FRED** | Macro uniquement, **pas d'OHLCV equity** (c'est le socle du Step 47). | Macro/taux/crédit (Step 47). |

## Décision en deux horizons (récapitulatif)

- **MVP local gratuit/faible coût** : **Stooq** (primaire ETF/liquides) + **Tiingo** (upgrade
  div/splits séparés). Yahoo = cross-check. **Toujours étiqueté `survivorship_free = false`**
  et limité aux instruments où c'est acceptable (ETF, indices, grands liquides).
- **Robuste / professionnel survivorship-free** : **Norgate** (reco solo) ; **CRSP** si
  affilié ; **EODHD/Polygon** en alternative cloud. Requis **dès** qu'on fait du single-name
  cross-sectional/factor/événementiel.

## Garde-fous de décision (non négociables)

- **Ne jamais** traiter l'adjusted close de Yahoo (ni d'aucun provider) comme **vérité PIT**
  sans caveat ; préférer **raw + actions → reconstruction** (cf design dédié).
- **Ne pas** utiliser Alpaca seul comme provider historique principal (profondeur/couverture
  insuffisantes).
- Un provider **gratuit peut suffire pour ETF macro/cross-asset**, **pas** pour prétendre à
  une vérité survivorship-free sur **actions individuelles**.
- Tout dataset entre dans le lab avec un **`known_at`** et est enregistré comme `source` +
  `dataset_snapshot` dans le registre (45F).
