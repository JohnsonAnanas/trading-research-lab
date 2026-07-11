# H09 Frozen Re-run Protocol (Step 134)

> ⚠️ Le re-run du test H09 doit être **bit-identique** au Step 131 côté cadre. Le runner **refuse**
> si un élément figé a changé. **Aucun retuning.**

## Commande exacte (inchangée)

```bash
python tools/run_h09_backtest.py --go
```

- `--go` obligatoire (sinon refus). Pas d'autres flags : la spec, le split, les benchmarks, le
  cost model et l'horizon (21) sont **lus depuis le code figé**, pas paramétrables en ligne de
  commande (impossible de retuner par accident).

## Gate d'intégrité (déjà implémenté)

`_integrity_gate()` dans `tools/run_h09_backtest.py` **lève `SystemExit`** si :
- les seuils spec changent (`TECH_MIN/BREADTH_MAX/DISPERSION_MAX/HORIZON` ≠ 0.05/0.50/0.12/21),
- les régimes exclus changent,
- l'OOS split ≠ 2025-01-01→2026-06-08,
- l'ensemble des benchmarks change,
- `cost_bps(1.0) ≠ 4.0`.

Les hashes source des 4 modules figés sont écrits dans `step131_integrity_manifest.json` :
`spec=ac03fa199f4e3f4b · split=66f7e9d68d804ee9 · benchmark=3eb0198692110b98 · cost=fdd70262bb4ee5bb`.
Un re-run produit un nouveau `run_id` (dépend des données), mais **les 4 hashes doivent rester
identiques** ; sinon le test n'est plus le même et le résultat est invalide.

## Quand re-run ?

Seulement quand au moins un épisode H09 OOS devient `measurable` (forward 21j complet) — cf
`step133_h09_event_maturity.csv` / `step135_h09_power_audit.md`. Re-runner avant n'apporte rien
(le futur n'existe pas encore). **Ne pas** changer l'horizon, le split, ni la spec pour « avoir un
résultat ».

## Interdits

❌ modifier spec/split/benchmarks/cost/horizon · ❌ ajouter des flags de tuning · ❌ tester une autre
hypothèse dans le même run · ❌ regarder train/validation pour « ajuster » · ❌ promouvoir sur faible n.
