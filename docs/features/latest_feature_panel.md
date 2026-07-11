# Latest Feature Panel (Step 70)

_Panel read-only unifiant les features prix/cross-asset (Step 61) et macro/vol (Step 68), avec
statut d'audit (Steps 62/69) et caveats par feature. **Aucune interprétation/régime/signal.**_

## Où

`src/trading_lab/features/panel.py` — `build_latest_panel(price_latest, macro_latest,
price_audit, macro_audit)`.

## Statut du panel

- **BLOCKED** si un audit (Step 62 ou 69) ou une feature est FAIL.
- **WARN** si pas de FAIL mais des caveats/WARN.
- **READY_READ_ONLY** si propre.

Le snapshot de régime (Step 71) ne tourne que si le panel **n'est pas BLOCKED**.

## Contenu par feature

`value`, `group` (price_cross_asset | macro_vol), `family`/source, `audit_status`
(PASS/WARN/FAIL/UNAUDITED depuis l'audit), `caveats` (supporting, non-PIT, limited_history…).

## Résultat (2026-06-09)

**WARN** — 30 features, audits prix & macro WARN, 0 FAIL → exploitable en observation read-only.
Cf `reports/step70_latest_feature_panel_summary.md`.
