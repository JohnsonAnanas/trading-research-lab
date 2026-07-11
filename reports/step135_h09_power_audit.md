# Step 135 — H09 Statistical Power Audit

> ⚠️ **Pas de seuil magique.** On quantifie pourquoi 13 jours actifs / 0 mesurable est insuffisant
> et l'ordre de grandeur nécessaire pour un verdict utile. **Aucun rendement, aucun Sharpe.**

## Pourquoi 13 actifs / 0 mesurable est insuffisant

- **0 mesurable maintenant** : les 13 jours H09-actifs OOS tombent dans les 4 dernières semaines →
  aucun n'a un forward 21j complet → **rien à mesurer** (n effectif = 0).
- Même à maturité, **13 jours** ne sont pas 13 observations indépendantes.

## Caveat des fenêtres chevauchantes

Avec un horizon de **21 sessions** et des jours actifs **consécutifs** (3 épisodes de 1/5/7 jours),
les fenêtres forward se **recouvrent** fortement. Les observations indépendantes ≈ le **nombre
d'épisodes** (≈ 3), pas le nombre de jours (13). Traiter 13 jours chevauchants comme 13 tirages
gonflerait artificiellement la confiance — interdit.

## Ordre de grandeur pour un verdict utile (discussion, pas un seuil)

- L'unité d'observation pertinente est l'**épisode** (un événement de crowding ≈ 1 obs forward
  quasi-indépendante).
- Pour distinguer un effet d'un bruit avec une correction multiple-testing (deflated Sharpe, 20
  essais déjà considérés), il faut **plusieurs dizaines d'épisodes indépendants**, idéalement
  **répartis sur plusieurs cycles** (pas tous dans un seul régime de marché).
- 3 épisodes dans un seul mois ≈ **un seul micro-régime** → même matures, ils ne « prouvent » rien ;
  au mieux ils donneront une **première direction** (WATCH), jamais un edge.

## Conséquence

- À court terme (juin-juillet 2026), les 3 épisodes deviendront mesurables → un **premier signe de
  direction** (consistant avec le crowding ou non), mais statut plafonné **WATCH / NEEDS_MORE_OOS**.
- Pour un verdict robuste, il faut **plus de cycles** → extension historique (Step 136/137) pour
  accumuler des épisodes H09 indépendants **sans changer la définition** (sinon ce n'est plus H09).

→ La bonne réponse n'est pas « baisser l'horizon » ou « élargir la spec » (retuning), mais
**attendre la maturité** et **étendre l'historique** pour multiplier les épisodes indépendants.
