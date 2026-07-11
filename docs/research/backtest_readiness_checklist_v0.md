# Backtest Readiness Checklist v0 (Step 108)

> ⚠️ **Aucun backtest n'est autorisé tant que TOUS ces critères ne sont pas verts.** Survivre à la
> réfutation (Step 104) permet de *concevoir* un test ; cette checklist garde l'exécution honnête.
> **Pas encore de backtest dans ce repo.**

## Critères (gate avant le 1er backtest)

1. **PIT strict** — `known_at` par session/release (pas D+1 calendaire MVP). Cf
   `pit_hardening_design.md`. Chaque feature ne voit que ce qui est connu à `t`.
2. **Feature lineage** — chaque valeur tracée à un `source_snapshot_id` + politique known_at ;
   reproductible depuis le lake gitignoré.
3. **Univers explicite** — instruments, période, règles d'inclusion/exclusion **figés a priori**
   (pas de cherry-pick) ; biais de survivance documenté (Tiingo NON survivorship-free).
4. **Modèle de coûts v0** — frais + slippage + impact ; bornes de capacité. Un edge brut sans coûts
   n'est pas un edge.
5. **Benchmark défini** — comparaison vs buy-&-hold / risk-parity / régime-naïf **décidée avant**.
6. **Split train/test** — out-of-sample réservé ; idéalement walk-forward. Aucune décision prise sur
   l'OOS avant le test final.
7. **Pas d'abus de tests multiples** — nombre d'essais **journalisé** ; pas de p-hacking ; pas de
   re-tuning silencieux sur l'OOS.
8. **Deflated Sharpe plan** — correction pour le nombre d'essais (Bailey/López de Prado) décidée
   **avant** de regarder la perf.
9. **Capacity caveat** — taille AUM réaliste, liquidité des ETF, turnover.
10. **No-leakage audit** — re-vérifier qu'aucune feature n'utilise une donnée future (audit
    indépendant, comme Steps 60/62/69/90).

## État actuel (Step 110)

| critère | état |
|---|---|
| PIT strict | ❌ (D+1 MVP ; design fait, pas branché) |
| feature lineage | ✅ (snapshots + known_at policy) |
| univers explicite | ⚠️ (19 ETF + macro ; règles à figer) |
| coûts v0 | ❌ (pas de modèle) |
| benchmark | ❌ (à définir) |
| split train/test | ❌ |
| multiple-testing | ⚠️ (registre d'hypothèses en place ; compteur d'essais à brancher) |
| deflated Sharpe | ❌ (plan à écrire) |
| capacity | ⚠️ (ETF liquides ; turnover inconnu) |
| no-leakage audit | ✅ (pattern d'audit indépendant établi) |

→ **Verdict : NON backtest-ready.** Chemin minimal = PIT strict branché + coûts v0 + benchmark +
split + plan deflated-Sharpe. Cf mémo Step 110.
