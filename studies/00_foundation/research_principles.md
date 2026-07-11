# Research Principles

_DRAFT_V1 — 2026-06-08. Les règles non négociables. Si une étude ou un futur backtest
viole une de ces règles, il est invalide jusqu'à correction — quelle que soit la beauté
de la courbe._

## Les principes

### 1. Une hypothèse avant un test
On formule une thèse falsifiable **avant** de toucher aux données de test. Lancer 80
backtests puis garder le meilleur, c'est du data-mining (cf legacy : 95 variants ETF
batch → on a appris à exiger un walk-forward derrière). Le test sert à **réfuter**, pas
à découvrir après coup.

### 2. Un benchmark avant une performance
« +97 % » ne veut rien dire sans benchmark. Le legacy a trouvé `mom_60_top` à +97 % sur
test… pendant que SPY faisait +27 % et IWM +37 % en bull market. Toujours définir le
benchmark (buy-and-hold de l'asset, indice, stratégie naïve) **avant** de regarder le P&L.

### 3. Coûts et liquidité toujours inclus
Pas de backtest « sans frictions ». Transaction costs, slippage, bid-ask, borrow/short,
capacité, impact. Le legacy note qu'à 10 bps au lieu de 5, le Sharpe d'un candidat
chutait de 0,05-0,10. Un edge qui ne survit pas aux coûts n'est pas un edge.

### 4. Pas de lookahead
Aucune information non disponible à l'instant de décision ne doit entrer dans le signal.
Filing time, pas event date. Close d'aujourd'hui ≠ exécutable à l'open d'aujourd'hui.
Estimations consensus telles que connues à la date, pas révisées a posteriori.

### 5. Pas de survivorship bias
L'univers doit inclure les morts : delistings, faillites, halts, tickers réutilisés.
Le legacy a flaggé que l'univers Alpaca « shortable + marginable » ne contient que des
**survivants** de 2026 — un biais haussier subtil qui peut à lui seul expliquer un edge
long-only apparent.

### 6. Pas de data snooping
Plus on teste d'hypothèses sur le même jeu de données, plus on trouvera du faux positif
par chance. On budgète les tests, on garde de l'out-of-sample vierge, et on applique une
correction multiple testing (cf [`../03_research_protocol/backtest_standards.md`](../03_research_protocol/backtest_standards.md)).

### 7. Séparer discovery / validation / live observation
Trois phases étanches, trois jeux de données distincts :
- **Discovery** : on génère des idées (in-sample, exploratoire).
- **Validation** : on confronte à de l'out-of-sample/walk-forward jamais vu en discovery.
- **Live observation** (shadow) : on log les décisions en temps réel sans capital, avant
  tout paper trade.
On ne « repasse » jamais un échec de validation en re-tunant sur les mêmes données.

### 8. Documenter les échecs
Un KILL est un résultat scientifique. On écrit *pourquoi* une idée est morte (régime,
overfit, coûts, données). Le legacy le faisait bien (verdicts 15.4, 17.4) — on garde
cette discipline. Un échec documenté évite de re-tester la même impasse.

### 9. Comprendre > optimiser
On préfère expliquer **pourquoi** un edge existe (prime de risque, contrainte, biais,
flux) plutôt que trouver le paramètre qui maximise le Sharpe. Un edge sans mécanisme est
fragile : on ne sait pas quand il cessera de marcher. L'optimisation de paramètres est le
dernier recours, jamais le point de départ.

### 10. Accepter que ~90 % des idées doivent mourir
La sélection est le cœur du métier. Le but n'est pas d'avoir raison souvent, mais de
**tuer vite et pas cher** les mauvaises idées et de protéger les rares bonnes. Le coût
d'un KILL rapide est faible ; le coût d'un faux edge promu en capital est élevé.

## Règle de coût-effort (leçon legacy)

L'effort dépensé n'est pas une preuve de qualité. Phase 13 a coûté ~33 h wall pour
**zéro signal** ; Phase 15 a tranché en ~35 min. **Concevoir le test pour qu'il puisse
échouer vite et pas cher** est un principe de design, pas un détail d'implémentation.

## Posture face à un « beau » résultat

Un résultat spectaculaire (gros gap test ≫ train, Sharpe > 2, courbe trop lisse)
déclenche une **suspicion accrue**, pas de l'enthousiasme. La première question n'est
pas « combien ça rapporte ? » mais « **par quel biais ce chiffre pourrait-il être
faux ?** ». On essaie de casser l'idée avant de l'aimer.
