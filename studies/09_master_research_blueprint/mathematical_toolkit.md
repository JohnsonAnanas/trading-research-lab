# Mathematical Toolkit

_DRAFT_V1 — 2026-06-08. Les outils maths/stats indispensables. Par outil : **rôle · note clé ·
piège**. Approfondit [`../01_market_knowledge/market_mechanics.md`](../01_market_knowledge/market_mechanics.md)._

## Rendements & performance
- **Log returns** — `ℓ = ln(P_t/P_{t-1})`, additifs dans le temps. *Piège* : moyenner des
  simples ≠ CAGR.
- **Compounding / CAGR** — `(V_fin/V_init)^(1/an) − 1`. *Piège* : **volatility drag**,
  `géo ≈ arith − σ²/2`.
- **Volatility** — `σ_an = σ_j·√252` (realized) vs implied. *Piège* : √252 suppose i.i.d.
  (faux) ; la vol ≠ le risque (ignore queues/asymétrie).
- **Drawdown** — perte depuis le sommet ; Calmar = CAGR/maxDD. *Piège* : le maxDD backtest est
  un minorant optimiste (1 tirage).
- **Skew / kurtosis** — asymétrie / épaisseur des queues. *Piège* : Sharpe seul masque un
  profil short-vol (skew très négatif).
- **Sharpe / Sortino / Calmar** — risk-adjusted (vol totale / downside / maxDD). *Piège* :
  Sharpe gonflé par la sélection (cf Deflated Sharpe, Bailey-López de Prado 2014).

## Relations & structure
- **Correlation / beta** — co-mouvement / sensibilité marché (`β = cov/var`). *Piège* :
  **instable**, → 1 en crise.
- **Rolling regression** — exposition factorielle dans le temps (alpha/bêta glissants).
  *Piège* : fenêtre arbitraire ; lookahead si fit sur le futur.
- **PCA / factor decomposition** — réduire la cross-section à quelques facteurs (marché,
  value, momentum…). *Piège* : facteurs non interprétables ; instabilité.
- **Z-score** — standardisation `(x−μ)/σ` pour signaux/normalisation. *Piège* : μ/σ doivent
  être **expanding/rolling** (pas full-sample → lookahead).

## Signal & exécution
- **Signal decay** — vitesse d'érosion d'un signal (demi-vie). *Piège* : un signal connu se
  crowd et décroît ; mesurer la persistance.
- **Turnover** — taux de rotation ; pilote les coûts. *Piège* : haut turnover = mort sous
  coûts (legacy : > 1500 %/an = rejet automatique).
- **Cost model** — bps (slippage + spread + commission) × turnover ; impact/capacité.
  *Piège* : proxy turnover-only optimiste ; tester la sensibilité (5 vs 10 vs 25 bps).
- **Capacity** — AUM max avant que l'impact ne tue l'edge. *Piège* : edge small-cap = prime
  d'illiquidité déguisée.
- **Kelly / risk sizing** — taille optimale (fraction de Kelly) ; vol targeting. *Piège* :
  Kelly plein = ruine en pratique (estimation bruitée) → fraction prudente.
- **Tail risk** — VaR/Expected Shortfall, pire jour/semaine. *Piège* : VaR sous-estime les
  queues ; ES + stress scénarios.

## Validation (le cœur)
- **Robustness** — plateau de paramètres, pas un pic isolé. *Piège* : optimum fragile = overfit.
- **Walk-forward** — fenêtres glissantes train/test (≥3 folds). *Piège* : 1 seul split insuffisant.
- **Cross-validation temporelle** — purged/embargoed CV (López de Prado 2018) pour éviter la
  fuite entre folds. *Piège* : k-fold standard fuit (corrélation temporelle).
- **Multiple testing** — corriger pour le nombre d'essais (Bonferroni, FDR, **Deflated
  Sharpe**). *Piège* : tester N stratégies et garder la meilleure = faux positif quasi garanti
  (Harvey-Liu-Zhu 2016 ; Bailey-López de Prado 2014).
- **Regime detection** — classifier l'état de marché ; reporter la perf **par régime**.
  *Piège* : régimes rares (peu d'observations) ; sur-fit du classifieur.
- **Overfitting** — le danger central. *Piège* : plus on cherche, plus on trouve du bruit
  qui ressemble à un edge.

## Règle synthétique
> Un résultat n'est crédible que **net de coûts**, **out-of-sample**, **multi-régimes**,
> **stable en paramètres**, et **corrigé du nombre d'essais**. Tout le reste est une
> hypothèse, pas une preuve. Cf [`validation_philosophy.md`](validation_philosophy.md).
