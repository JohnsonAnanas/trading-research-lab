# Step 88 — Sector Breadth Acquisition + Fetch (under GO)

_Fetch Tiingo des 11 ETF sectoriels SPDR (même pipeline que Step 57/58). **Token requis via env
`TIINGO_API_TOKEN` (jamais affiché/committé) + GO + réseau.** Aucune stratégie/signal/PnL._

## Conditions d'exécution

- `TIINGO_API_TOKEN` **présent** dans l'environnement (présence vérifiée, valeur jamais lue/loggée).
- GO + `allow_network=True` (sinon refus propre avant tout réseau — garde du Step 57).

## Résultat : 11/11 réussis

XLK, XLY, XLC, XLF, XLI, XLE, XLP, XLU, XLV, XLRE, XLB — **1616 lignes chacun**, couverture
**2020-01-02 → 2026-06-08**. `token_was_logged=False`.

## Audit qualité (Step 58, vintage-agnostique)

**WARN** (11/11) : 0 doublon, 0 violation OHLC, ~62 « gaps » de jours ouvrés (jours fériés,
normal), 1-2 outliers de rendement quotidien par série (≈ COVID mars-2020 / bornes
d'ajustement raw) — cohérent avec les 8 ETF de base (Step 58). known_at = fetch time (non-PIT MVP).

Détail : `step88_sector_quality.json`, `step88_sector_quality_matrix.csv`. Manifeste (métadonnées
seules, sans token, sans OHLCV brut) : `step88_sector_fetch_manifest.json`.

## Garde-fous

✅ token jamais affiché/committé · ✅ refus propre sans GO/token · ✅ data/lake + registry
gitignorés · ✅ no-strategy/signal/PnL. Universe sectoriel disponible pour la breadth (Step 89+).
