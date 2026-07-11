# Step 84 — Decision Memo: Monitor Correctness v1 + Revalidation

> ⚠️ **NOT A STRATEGY / NOT A SIGNAL / NOT ADVICE.** Read-only ; seuils illustratifs ; aucun PnL,
> backtest, buy/sell, allocation.

_« On corrige la physique des données avant toute ambition de stratégie. »_

## 1. Le bug crédit est-il corrigé ?

**Oui.** Registre d'unités canoniques (`features/units.py`) : OAS crédit canonique = **bps** ;
conversion percent→bps à l'émission (2.76 % → 276 bps ; +0.75 pp → +75 bps). **Seuils du monitor
INCHANGÉS** (correction d'unité, pas de calibration). Audit Step 69 reste **0 FAIL**. Test prouve
que credit_stress est **redevenu atteignable** depuis une entrée en %.

## 2. Les régimes morts se déclenchent-ils maintenant ?

**2 sur 3.** `recovery` 0→**13 jours**, `credit_stress` 0→**2 jours**. `deleveraging` toujours **0**
(combinaison stricte + le drawdown 2022 est **hors couverture OAS**). credit_stress reste rare car
HY OAS n'a **jamais dépassé 461 bps** sur la fenêtre couverte (pas de blowout 2023-2026 ; 2020 et
mars-2023 sont avant le début des OAS).

## 3. La part de sideways baisse-t-elle pour une bonne raison ?

**Non — elle monte (48.5 % → 53.0 %).** En v0, `growth_risk_on` était **gonflé** par le bug
(`hy_oas_level < 300` toujours vrai en %). Corrigé en bps, growth devient **sélectif** (119→33
jours, économiquement juste) ; ses jours retombent en sideways. Donc le fix **améliore la
correctness**, et révèle que la part « sideways » est surtout un **fallback** → à scinder
(`no_clear_signal` vs vrai range, Step 83).

## 4. 2022 et 2023 sont-ils mieux décrits ?

**Pas encore.** **2023 banking** reste invisible = **couverture de données** (OAS PIT commencent
2023-06, après mars 2023). **2022 rates** reste sous-détecté = **définition** (`dgs10_change_20d>0.5`
≈ p96 de la distribution, trop strict pour des hausses graduelles — Step 82). Ni l'un ni l'autre
n'était un problème d'unité.

## 5. Le monitor v1 est-il acceptable pour observation quotidienne ?

**Oui, en read-only avec caveats.** Vol (COVID), leadership growth, courbe : robustes. Crédit
désormais **correct en unité** (mais historique court). À utiliser comme **observation**, jamais
comme décision. Restent à traiter : taxonomie sideways (Step 83), définitions rates/growth (Step 82),
known_at PIT.

## 6. Qu'est-ce qui reste trop fragile ?

- **OAS crédit PIT ~3 ans** et **démarre après mars 2023** → stress crédit majeurs invisibles.
- **deleveraging** jamais déclenché (combo + gap data).
- **rates_stress** définition trop stricte (graduel non capté).
- **sideways = fallback indistinct** (53 %) → à relabeler (`no_clear_signal`).
- **known_at non-PIT** pour prix/FRED/CBOE (gate D+1 MVP).

## 7. Quelle est la prochaine brique ?

D'abord **finir la correctness** (implémenter la taxonomie v1 Step 83 + les définitions rates/growth
Step 82 + known_at PIT + extension crédit). **Ensuite**, parmi *sector breadth / options-vol-surface
/ earnings-flows*, la prochaine brique de **données** recommandée est **sector breadth** :
- précurseur **central** du blueprint Step 47 (breadth/leadership/dispersion) ;
- comble `broadening_cyclical` et `sector_dispersion_63d` (proposé, non peuplé) ;
- données ETF sectoriels **gratuites** (Tiingo, même pipeline que les 8 ETF), faible coût/effort.
options/vol-surface = haute valeur mais **payant/complexe** ; earnings/flows = **P4 bruité**.

## Ce qu'on ne fait PAS

❌ stratégie/signaux/allocation · ❌ backtest/PnL · ❌ calibrer les seuils sur la performance ·
❌ traiter un label comme actionnable · ❌ substituer du non-PIT silencieusement · ❌ legacy.

Backlog machine : `step78_next_research_backlog.json` (toujours valable) ; diagnostics v1 :
`step80_84_diagnostics_v1.json`.
