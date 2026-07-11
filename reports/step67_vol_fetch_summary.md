# Step 67 Part B — Volatility Fetch (Executed under GO)

_Fetch VIX/VIX3M depuis CBOE public sous GO. **Aucun contournement, aucune clé, aucun
régime/signal/stratégie/backtest.**_

## Commande

```text
python tools/execute_vol_fetch_plan.py --plan reports/step63_macro_fetch_plan.json \
  --lake-root data/lake --registry data/registry.sqlite \
  --manifest reports/step67_vol_fetch_manifest.json --allow-network --go
```

## Résultat : CBOE OK (2/2), pas de fallback nécessaire

| série | source | rows | min_date | max_date | max value |
|---|---|---|---|---|---|
| VIX | **CBOE** | 9202 | 1990-01-02 | 2026-06-08 | 82.69 |
| VIX3M | **CBOE** | 4205 | 2009-09-18 | 2026-06-08 | 72.98 |

- **CBOE accessible** (CSV public `cdn.cboe.com`, **pas d'anti-bot**) → VIX et VIX3M fetchés
  directement. **FRED VIXCLS fallback : non utilisé.**
- **Term structure : READY** (VIX + VIX3M présents, chevauchement depuis 2009-09-18).
- `known_at = fetch time` (MVP non-PIT, closes finaux).

Manifeste : `step67_vol_fetch_manifest.json` (métadonnées seules, `vix3m_never_fabricated=true`,
`is_trade_signal=false`). data/lake + registry **gitignorés**.

## Garde-fous

✅ no-anti-bot · ✅ no-key · ✅ no-regime/signal/stratégie/backtest. Si CBOE avait échoué : VIX
→ FRED VIXCLS (niveau seulement), **VIX3M serait resté manquant** (jamais inventé).
