# What NOT To Do — Blacklist

_DRAFT_V1 — 2026-06-08. Liste noire méthodologique. Chaque item est une erreur payée (par le
legacy ou par la littérature). « Ne pas faire » est aussi structurant que « faire »._

## Données

1. **Stratégie sans données point-in-time.** Toute feature sans `known_at` est interdite en
   recherche causale. Donnée révisable non-vintage = lookahead garanti (→ ALFRED).
2. **Yahoo adjusted close comme vérité PIT.** Back-adjusté, recalculé rétroactivement, sans
   `known_at` → injecte du futur. Cross-check only.
3. **Univers survivorship-biaisé.** Tester sur les survivants d'aujourd'hui fabrique un faux
   edge long-only (leçon legacy : univers Alpaca « shortable » = survivants).
4. **Ignorer les corporate actions / total-return.** Reconstruire depuis raw + actions, jamais
   un « adjusted » opaque (sinon double-adjustment, ex/announce confondus).

## Méthode

5. **Optimisation de paramètres.** Chercher le jeu de params qui maximise le Sharpe = overfit.
   On exige un **plateau**, pas un pic ; comprendre *pourquoi* avant de tuner.
6. **Backtest mono-fenêtre.** Une seule fenêtre (ex. 2021-2026, 1 bear) n'est pas un tribunal.
   Exiger walk-forward + OOS multi-régimes.
7. **Multiplier les variantes sans hypothèse.** Lancer N backtests et garder le meilleur = faux
   positif quasi garanti (Harvey-Liu-Zhu 2016 ; corriger via Deflated Sharpe, Bailey-López de
   Prado 2014). Une hypothèse **avant** chaque test.
8. **Croire un Sharpe spectaculaire.** Gros gap test≫train, Sharpe > 2, courbe trop lisse →
   suspicion, pas enthousiasme. Chercher le biais avant d'aimer.
9. **Confondre narrative et edge.** Une belle histoire ≠ une inefficience testable. Exiger un
   mécanisme falsifiable (prime/contrainte/biais/flux), pas une justification *post hoc*.
10. **Ignorer coûts / slippage / turnover / capacité.** Un edge brut sans frictions est
    fantôme. Tester la sensibilité aux coûts ; turnover > ~1500 %/an = rejet.

## Processus & produit

11. **Paper trading trop tôt.** Le paper est un sandbox **après** la robustesse, pas avant —
    et jamais le centre de gravité (l'obsession paper-track était une erreur legacy).
12. **Passage au capital sans preuves / sans GO humain.** Aucune promotion automatique.
13. **Redécouvrir du bêta et l'appeler edge.** Régresser sur les facteurs ; un « edge » qui
    n'est que du momentum/bêta déguisé n'est pas nouveau (legacy : B_qqq_or_gld = bêta + hedge).
14. **Dériver de thèse silencieusement.** Relire la mission avant chaque step (le legacy a
    glissé de « whales » à « QQQ/GLD » sans décision explicite).
15. **Stat-arb / HFT pour un solo.** Overfit (stat-arb) et latence (HFT) = perdu d'avance.
    Rester sur l'horizon jours-mois et les primes structurelles.
16. **Tas de scripts.** Pas de scripts one-shot non versionnés ni de convention `stepNN` qui
    prolifère ; registre d'expériences + frontières de modules.

## En une phrase
> **Le danger n'est pas de manquer un edge ; c'est d'en croire un faux.** Toute la discipline
> sert à distinguer un edge réel d'un artefact de biais/overfit/chance de régime.
