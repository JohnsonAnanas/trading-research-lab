# Step 83 — Regime Taxonomy v1 Decision

> ⚠️ **Décision de taxonomie, règles non actionnables. Aucun signal/stratégie/PnL.**

## Problème

En v0/v1, `sideways_choppy` ≈ **53 %** des jours — mais c'est surtout un **fallback** : le label
attribué quand **aucune signature ne se déclenche**. On confond deux choses très différentes :
1. **Vrai marché sideways** : range réel, faible tendance, vol moyenne (un état descriptible).
2. **Absence de signal** : le monitor n'a rien matché (souvent à cause de seuils stricts / data
   manquante) — c'est une **information sur la confiance**, pas un régime.

## Décision v1

**Séparer les deux** (cf `step83_regime_state_spec_v1.csv`) :

- **`sideways_choppy`** devient un **vrai régime à evidence positive** : il faut
  `|spy_return_63d|` faible **ET** VIX modéré (bande) **ET** dispersion/leadership faibles. Sans
  cette evidence positive, ce n'est pas « sideways ».
- **`no_clear_signal`** (NOUVEAU, kind=fallback) : aucune signature matchée. **Non actionnable**,
  c'est une déclaration de confiance (« le monitor ne sait pas »), pas un régime de marché.
- **`unknown`** : inchangé — inputs insuffisants / début d'historique (abstention).

Ainsi la part « sideways » apparente se **scinde** en *vrai range* vs *no_clear_signal*, ce qui
révèle honnêtement combien du temps le monitor **décrit** vs **s'abstient**.

## Règles (non actionnables)

- Aucun de ces états n'émet de signal/allocation.
- `no_clear_signal` et `unknown` signalent explicitement une **faible information** → à traiter
  comme « ne pas conclure », jamais comme un état tradable.
- `sideways_choppy` (v1) n'est PAS « ne rien faire » : c'est un état de marché à evidence positive
  (utile pour la recherche mean-reversion plus tard, **pas** maintenant).

## Implémentation

Décision actée ici (spec v1). L'**implémentation** (relabel du fallback en `no_clear_signal` +
règle d'evidence positive pour `sideways_choppy`) est un **changement de code séparé** (prochain
step), pour ne pas mélanger décision et refactor. Spec machine : `step83_regime_state_spec_v1.csv`.
