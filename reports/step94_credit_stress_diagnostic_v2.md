# Step 94 — Credit Stress Diagnostic v2 (OAS PIT vs price proxy)

> ⚠️ **Read-only. Aucun PnL, aucun signal.** Compare la **vérité OAS PIT** (courte) au **proxy
> prix** (long) sur épisodes pré-déclarés — pour savoir si le proxy voit ce que l'OAS PIT ne voit pas.

## Résultat

| fenêtre | OAS PIT dispo ? | HYG drawdown min | HYG/TLT 63j min | HYG/SHY min |
|---|---|---|---|---|
| COVID crash 2020 (02-19→03-31) | **non** | **−22.4 %** | n/a* | n/a* |
| rates shock 2022 (01→10) | **non** | **−19.6 %** | −3.4 % | — |
| banking stress 2023 (03-08→03-31) | **non** | **−17.4 %** | −4.4 % | — |

\* début d'historique : le relatif 63j n'a pas encore 63 barres en mars 2020 ; le **drawdown HYG**
fonctionne dès le 1er jour et capte bien le krach.

## Conclusion

**Le proxy prix voit les 3 stress crédit majeurs que l'OAS PIT ne couvre pas.** L'OAS PIT
**commence 2023-06-09** → il est **aveugle** à COVID-2020, au choc 2022 **et au stress bancaire de
mars-2023** (juste avant son début). Le proxy HYG (drawdown −17 à −22 %) et HYG/TLT (risk-off)
**signalent clairement** ces épisodes.

## Implication méthodologique (sans mensonge)

- La couche **PIT crédit** reste l'OAS (vérité, 2023+) — `credit_stress` y reste fondé.
- La couche **proxy prix** (HYG/TLT/SHY, 2020+, **étiquetée non-PIT**) fournit le **contexte long**
  et alimente `early_cycle_reflation` (condition crédit-bénin pré-2023). Elle **ne remplace pas**
  l'OAS (cf `docs/data/credit_context_policy.md`).
- ⇒ Le « trou crédit » 2020-2023 est **comblé pour l'observation** (proxy), **sans** prétendre que
  c'est de l'OAS PIT. Honnête par construction (le prix est non-PIT par nature).

Données : `step94_credit_diagnostic_matrix.csv`, `step94_credit_stress_diagnostic.json`.
