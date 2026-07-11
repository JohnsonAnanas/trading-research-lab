# H09 — Pre-Registered Specification (Step 125)

> ⚠️ **Pré-enregistré AVANT tout résultat.** Figé : changer ces règles après avoir vu un résultat
> est interdit. Aucune perf ici. Code : `src/trading_lab/research/backtest/h09_spec.py`.

## Hypothèse

**H09** — « leadership tech étroit + breadth faible = **crowding**, pas un broad bull ». A survécu à
la réfutation non-PnL (Step 117 PASS : 120 j, multi-label, breadth ≠ VIX/SPY).

## État H09 (figé)

`h09_active = True` si **toutes** les conditions tiennent un jour `t` :
- `tech_vs_market_63d > 0.05` (tech clairement en tête),
- `sector_breadth_positive_63d < 0.50` (la majorité des secteurs ne participe pas),
- `sector_dispersion_63d <= 0.12` (crowding = leadership étroit, **pas** un blow-up de dispersion),
- **régime primaire NON** dans {volatility_shock, recession, credit_stress, deleveraging,
  liquidity_stress} (H09 parle d'**avancées étroites**, pas de cassures).

## Horizon de test (figé, AVANT résultat)

`HORIZON_TRADING_DAYS = 21` (≈ 1 mois). Utilisé **seulement** au test futur (Step 131), pas ici.

## Ce qui TUE H09 (figé)

1. jours H09-actifs < 0.5 % de l'échantillon (trop rare) — *actuel : 5.8 %, OK*.
2. l'état H09-actif est indistinguable de `growth_risk_on` (n'ajoute aucune information).
3. au test OOS, les périodes H09-actives ne montrent **aucun** comportement forward différent des
   benchmarks figés, **net de coûts**, après **deflated Sharpe**.

## Occurrence observée (dry-run, non-PnL)

94 jours H09-actifs (5.82 %) : train_design 67 · validation 14 · **oos_holdout 13**. Suffisant pour
un test OOS limité (échantillon OOS petit → caveat de puissance).

## Garde-fous

`is_trade_signal=False`. L'état → **exposition théorique** seulement (active/inactive), jamais une
allocation ni un ordre (`exposure.py`, Step 126). Caveat connu : la confirmation crowding *complète*
voudra le **skew options** (H20) ; la version breadth est testable maintenant, mais c'est une
version **partielle** de la thèse de crowding.
