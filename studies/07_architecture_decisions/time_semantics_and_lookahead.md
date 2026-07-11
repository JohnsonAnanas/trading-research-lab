# Time Semantics & Lookahead

_DRAFT_V1 — 2026-06-08. Le glossaire du temps et le catalogue des pièges de lookahead.
Complète [`adr_0001_point_in_time_data_model.md`](adr_0001_point_in_time_data_model.md). À
traiter comme une checklist mentale avant toute feature ou backtest._

## Glossaire du temps

| Terme | Définition | Exemple |
|---|---|---|
| **event_time** (observation_time) | Quand le fait s'est produit dans le monde. | Clôture de la barre du 31/03 ; fin du trimestre fiscal ; transaction insider. |
| **known_at** (release_time) | Quand le fait est devenu **connaissable** publiquement. **Le temps qui compte pour décider.** | Publication du communiqué earnings (T+30) ; `filing_time` d'un Form 4 ; release FRED. |
| **ingest_time** | Quand le lab a récupéré la donnée. | 2026-06-08 14:32 lors d'un fetch. |
| **revision_time** | Quand une valeur révisable a été corrigée. | GDP Q1 révisé le 30/05. |
| **valid_from / valid_to** | Fenêtre pendant laquelle une **version** d'un fait est la valeur connue. | La 1ʳᵉ estimation GDP est `valid` du 30/04 au 30/05, puis remplacée. |
| **decision_time (t)** | L'instant où une stratégie prend une décision. Ne peut voir que `known_at ≤ t`. | Décision à la clôture du 10/05. |
| **execution_time** | Quand l'ordre est exécuté (toujours > decision_time). | Open du 11/05. |

**Invariant fondamental :**
> Une décision à `t` ne voit que les faits dont `known_at ≤ t` (et, pour les révisables, la
> version dont `valid_from ≤ t < valid_to`). L'exécution se fait à `execution_time > t`.

## Pièges de lookahead classiques (à éviter)

1. **Barre du jour utilisée pour décider puis exécuter au même prix.** Décider sur la
   clôture de t et exécuter à la clôture de t = impossible en réel. → décision t, exécution t+1.
2. **Donnée révisée utilisée à la place de la donnée alors connue.** Backtester avec le GDP
   final au lieu du GDP first-print → on « savait » l'avenir. → vintages (ALFRED).
3. **Fundamentals datés à la fin de période** au lieu du filing. EPS du Q1 « connu » le 31/03
   au lieu du communiqué (T+30-45). → `known_at = filing/communiqué`.
4. **Survivorship** : univers ne contenant que les survivants d'aujourd'hui → edge long-only
   artificiel (45C R10, leçon legacy : univers Alpaca shortable = survivants). → univers
   point-in-time avec les morts.
5. **Moyenne/indicateur incluant la barre courante** (ex. breakout `close >= max(high[-21:])`
   incluant `high[t]`). → exclure la barre courante (`high[-21:-1]`).
6. **Index/constituants futurs** : tester une stratégie sur les membres actuels du S&P500 sur
   l'historique → inclut des entreprises pas encore dans l'indice. → membership PIT.
7. **Corporate action appliquée avant son annonce** : ajuster un prix d'un split connu plus
   tard. → `known_at = announce_date`.
8. **Normalisation/scaling sur tout l'échantillon** (z-score avec moyenne/écart-type calculés
   sur train+test) → fuite d'information. → fit sur train seulement, expanding/rolling.
9. **Timestamp de news antidaté / imprécis** : utiliser l'heure de l'événement narratif au
   lieu de la publication. → `known_at = horodatage source`.
10. **Forward-fill qui dépasse le raisonnable** : propager une valeur manquante au-delà de sa
    pertinence, masquant une donnée réellement absente. → ffill borné + MISSING explicite.
11. **Sélection a posteriori** : choisir l'univers/les paramètres en connaissant les résultats
    futurs (data-snooping). → design figé avant de voir les résultats (45B principe #1).
12. **Calendrier/timezone** : aligner des données de fuseaux différents sans tenir compte du
    décalage de publication. → tout en UTC + lag de publication par série.

## Tests conceptuels à imposer plus tard (non codés ici)

> Spécifiés pour le futur harnais (Step 45E+), pas implémentés en 45D.

- **Test « known_at obligatoire »** : refuser toute feature/dataset sans colonne `known_at`.
- **Test « ASOF monotonie »** : pour un `t` donné, recalculer une feature ne doit jamais
  changer si on ajoute des données `known_at > t` (immunité au futur).
- **Test « vintage »** : un backtest rejoué avec les vintages d'époque doit donner le même
  résultat qu'à l'origine (reproductibilité).
- **Test « shift-invariance »** : décaler artificiellement `execution_time` d'un jour ne doit
  pas améliorer la performance (sinon lookahead à l'entrée).
- **Test « survivorship »** : comparer la performance sur univers survivants vs univers PIT
  complet ; un écart suspect = biais.
- **Test « no current bar »** : vérifier qu'aucun indicateur n'inclut la barre de décision.

## Règle finale

> **Toute feature sans `known_at` explicite est interdite.** Toute décision à `t` ne voit que
> ce qui était connu avant `t`. Ces deux phrases résument toute l'architecture temporelle.
