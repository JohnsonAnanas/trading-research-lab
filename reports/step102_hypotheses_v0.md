# Step 102 — First 20 Falsifiable Edge Hypotheses

> ⚠️ **Hypothèses, PAS des stratégies.** Claims falsifiables sur la mécanique de marché. **Aucun
> rendement forward, aucun PnL, aucun signal.** Chacune destinée à être réfutée avant tout test.

_Code : `src/trading_lab/research/hypotheses_v0.py` ; détail machine : `step102_hypotheses_v0.json`._

## Par catégorie (8)

**regime_transition** — H01 (stress précédé par vix↑ + crédit↓), H02 (reflation→inflation mesurable),
H03 (transition_risk concentré avant les changements).
**regime_persistence** — H04 (régimes réels plus persistants que no_clear), H05 (vol shocks courts vs
trends longs).
**cross_asset_confirmation** — H06 (risk-off dans 2 actifs à la fois), H07 (commodity n'est inflation
que si l'énergie confirme), H08 (inversion courbe + leadership défensif co-occurrent).
**breadth_rotation** — H09 (tech étroit = crowding, pas breadth), H10 (tilt cyclique large = broadening
durable), H11 (dispersion pique aux transitions).
**credit_stress_proxy** — H12 (proxy précède l'OAS PIT sur 2023+), H13 (proxy voit les stress que
l'OAS rate), H14 (crédit-vol stress conjoint).
**volatility_compression_expansion** — H15 (compression term-structure précède l'expansion vol),
H16 (calme + faible dispersion précèdent une expansion de dispersion).
**reflation_sequence** — H17 (reflation précède inflation dans le temps), H18 (reflation dépend d'une
base de taux basse).
**crowding_bubble_precursor** — H19 (euphorie étroite, rare, clusterisée), H20 (crowding nécessite le
skew options pour confirmer).

## Forme de chaque hypothèse

mécanisme économique · données nécessaires · dépendances features · **conditions de falsification** ·
risque de faux positif · horizon attendu · **pourquoi ce n'est pas du bêta**. Validé (chaque
hypothèse DOIT être falsifiable).

## Cadre

Ces 20 sortent de la carte v4 (régimes, breadth, proxy crédit). Elles passent ensuite par :
enregistrement registre (Step 103) → réfutation (Step 104) → screening structurel (Step 105) →
priorisation (Step 109). **Aucune ne peut devenir stratégie sans survivre à la réfutation + un test
honnête futur.**
