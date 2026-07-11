# Step 129 — GO / NO-GO Decision for the First Limited Backtest

> ⚠️ **On ne lance PAS le backtest ici.** Décision de *préparation*. Le backtest réel est **Step
> 131** et exige un **GO explicite de Damien**. Aucun PnL.

## Toutes les cases backtest-readiness sont-elles vertes ?

**Oui — preflight = PASS** (`step127_128_preflight.json`) :
- ✅ PIT strict (`known_at_mode=strict_market_calendar`, `lookahead_fail=0`)
- ✅ cost model v0 présent, non-optimisé
- ✅ 4 benchmarks figés (pré-résultat)
- ✅ split figé, OOS 2025-2026 réservé
- ✅ features H09 présentes
- ✅ returns NON calculés (dry-run correct)
- ✅ OOS H09-actifs = 13 (≥ 10)
- ✅ plan deflated-Sharpe, un seul test autorisé (H09)

## Ce qui reste caveaté

- **Échantillon OOS petit** : 13 jours H09-actifs sur le holdout → **faible puissance** ; le test
  sera *limité* et son verdict prudent.
- **Thèse partielle** : H09 (breadth) est la version *price-only* du crowding ; la confirmation
  complète voudra le **skew options** (H20, non acheté).
- **Un seul cycle** (2020-2026) → généralité limitée.
- **Cost model simple** (conservateur mais v0).

## H09 est-elle assez propre pour un seul test ?

**Oui** : pré-enregistrée (`h09_pre_registered_spec.md`), seuils/exclusions/horizon/kill figés, a
survécu à la réfutation non-PnL (Step 117), distincte des proxys VIX/SPY, occurrence suffisante.

## Commande exacte qui lancerait le backtest **si GO Damien** (Step 131, à implémenter)

```bash
# N'EXISTE PAS ENCORE — sera créée au Step 131, sous GO explicite :
python tools/run_h09_backtest.py --go --oos-holdout-only \
    --spec docs/research/h09_pre_registered_spec.md \
    --benchmarks spy_buy_hold,qqq_buy_hold,ew_sector_basket,naive_growth_risk_on \
    --cost-model v0 --deflated-sharpe
```

Aujourd'hui, seul le **preflight** existe :
```bash
python tools/h09_backtest_preflight.py   # dry-run, AUCUN rendement
```

## Décision

**Framework : GO (vert).** **Backtest réel : NO-GO** jusqu'à un **GO explicite de Damien** pour le
Step 131. Le cadre est prêt ; rien ne sera mesuré en performance sans cet accord.
