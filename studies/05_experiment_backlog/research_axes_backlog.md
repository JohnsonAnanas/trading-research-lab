# Research Axes Backlog

_DRAFT_V1 — 2026-06-08. Les axes de recherche candidats, priorisés. Pour chaque axe :
**pourquoi ça peut marcher / données nécessaires / difficulté / priorité / premier test
possible (plus tard) / risques**. Priorité informée par les leçons legacy (single-name
whale déprioritisé, régime/macro remonté). Aucun de ces tests n'est lancé maintenant —
c'est un backlog._

## Ordre de priorité (synthèse)

| Rang | Axe | Priorité |
|---|---|---|
| 1 | Macro liquidity / rates / credit (régime) | P1 |
| 2 | Cross-asset signals | P1 |
| 3 | Volatility / options (VRP) | P2 |
| 4 | Momentum / trend | P2 |
| 5 | ETF flows / positioning | P2 |
| 6 | Earnings revisions | P2 |
| 7 | Sector leadership / breadth | P3 |
| 8 | Value / quality / factor premia | P3 |
| 9 | Defensive / cash regimes (overlay) | P3 |
| 10 | 13F / Form 4 institutional positioning | P3 |
| 11 | Event-driven earnings | P3 |
| 12 | Commodities / inflation | P3 |
| 13 | Insider / Form 4 (single-name) | P4 |
| 14 | News / narrative detection | P4 |

---

### 1. Macro liquidity / rates / credit — P1
- **Pourquoi** : le régime macro (liquidité banques centrales, courbe des taux, spreads de
  crédit) conditionne quelles autres familles d'edge marchent. Méta-signal. Leçon legacy :
  le régime domine tout.
- **Données** : FRED (taux, OAS crédit, net liquidity WALCL/RRP/TGA). Gratuit, profond.
- **Difficulté** : faible-moyenne.
- **Premier test possible** : un indicateur de régime composite (taux + crédit + liquidité)
  conditionne-t-il le rendement risk-adjusted d'un simple long equity ?
- **Risques** : relations instables/non stationnaires ; délais longs et variables.

### 2. Cross-asset signals — P1
- **Pourquoi** : les marchés se parlent (crédit prévient l'equity, courbe prévient le
  cycle, or/USD signalent le stress). Signaux souvent plus robustes que single-asset.
- **Données** : OHLCV multi-classes + taux + crédit (tout P1-P2, gratuit).
- **Difficulté** : moyenne.
- **Premier test** : un stress crédit (HY OAS) prédit-il une réduction d'exposition equity
  profitable ?
- **Risques** : corrélations qui sautent en crise ; data-snooping cross-asset (beaucoup de
  paires testables → multiple testing).

### 3. Volatility / options (VRP) — P2
- **Pourquoi** : la **volatility risk premium** (IV > RV en moyenne) est l'une des primes
  les plus documentées et robustes.
- **Données** : VIX & term structure (gratuit), puis chaînes options indices (moyen-cher).
- **Difficulté** : moyenne (indices) → élevée (single-name).
- **Premier test** : capturer la VRP via un proxy IV/RV sur SPX — survit-elle aux coûts et
  au tail risk ?
- **Risques** : profil **short-vol** (pertes de queue catastrophiques) ; exécution options.

### 4. Momentum / trend — P2
- **Pourquoi** : time-series momentum documenté sur toutes classes d'actifs (Moskowitz
  2012) ; le legacy a vu mom_60_top et les vol-target+trend filter marcher (ambigus mais
  réels).
- **Données** : OHLCV (P1).
- **Difficulté** : faible.
- **Premier test** : TS-momentum cross-asset (ETF indices/commodities/taux) avec
  vol-targeting — walk-forward multi-régimes.
- **Risques** : **régime-dependent**, momentum crashes, whipsaw en range, lag MA (COVID).

### 5. ETF flows / positioning — P2
- **Pourquoi** : flux forcés (rebalancing, marges, hedging) → mouvements mécaniques court
  terme.
- **Données** : flux ETF (estimables via Δ AUM), options positioning (gamma/skew).
- **Difficulté** : moyenne.
- **Premier test** : un extrême de positioning options (skew/put-call) prédit-il un
  retournement court terme ?
- **Risques** : données retardées/estimées ; « crowded » peut le rester longtemps.

### 6. Earnings revisions — P2
- **Pourquoi** : la **révision** d'estimations (pas le niveau) est un facteur documenté ;
  drift post-révision.
- **Données** : estimates point-in-time (moyen-cher), prix.
- **Difficulté** : moyenne-élevée (PIT des estimés).
- **Premier test** : trier un univers liquide par momentum de révision — surperforme-t-il
  net de coûts en cross-section ?
- **Risques** : survivorship des estimés, herding analystes, coût des données.

### 7. Sector leadership / breadth — P3
- **Pourquoi** : la largeur (breadth) et le leadership sectoriel renseignent sur la santé
  d'une tendance.
- **Données** : OHLCV sectoriel + indices (P1).
- **Difficulté** : faible-moyenne.
- **Premier test** : un indicateur de breadth conditionne-t-il l'exposition equity de façon
  profitable ?
- **Risques** : nombreuses définitions de breadth → data-snooping.

### 8. Value / quality / factor premia — P3
- **Pourquoi** : primes factorielles classiques et persistantes.
- **Données** : fundamentals **point-in-time** (difficile), prix.
- **Difficulté** : élevée (PIT fondamental).
- **Premier test** : un facteur quality (rentabilité/levier) sur univers liquide, net de
  coûts, par régime.
- **Risques** : value traps, sensibilité aux taux, point-in-time fondamental coûteux.

### 9. Defensive / cash regimes (overlay) — P3
- **Pourquoi** : savoir **quand ne pas être exposé** (cash/défensif) est un edge en soi
  (réduction de drawdown).
- **Données** : régime macro + vol + crédit (P1-P2).
- **Difficulté** : moyenne.
- **Premier test** : un overlay défensif (réduit l'expo en stress) améliore-t-il le Calmar
  d'un long equity sans tuer le CAGR ?
- **Risques** : whipsaw, sous-performance en bull (le coût de l'assurance).

### 10. 13F / Form 4 institutional positioning — P3
- **Pourquoi** : positioning institutionnel comme **contexte** (concentration,
  accumulation), pas comme timing.
- **Données** : 13F/Form 4 (adapters legacy existants), gratuit.
- **Difficulté** : moyenne (déjà partiellement fait).
- **Premier test** : l'accumulation institutionnelle agrégée (pas single-name) a-t-elle un
  pouvoir prédictif de régime sectoriel ?
- **Risques** : ⚠️ **leçon legacy — faible en signal primaire** ; 13F T+45 périmé, longs only.

### 11. Event-driven earnings — P3
- **Pourquoi** : post-earnings announcement drift (PEAD) documenté.
- **Données** : calendrier earnings, surprises, prix.
- **Difficulté** : moyenne.
- **Premier test** : PEAD sur surprises extrêmes, univers liquide, net de coûts.
- **Risques** : crowding du PEAD (érodé depuis sa découverte), coûts/turnover élevés.

### 12. Commodities / inflation — P3
- **Pourquoi** : exposition inflation, term structure (carry roll), diversification.
- **Données** : futures commodities (term structure), inflation breakevens (FRED).
- **Difficulté** : moyenne.
- **Premier test** : carry commodities (backwardation) sur un panier — robuste par régime ?
- **Risques** : saisonnalité, chocs d'offre imprévisibles, capacité.

### 13. Insider / Form 4 single-name — P4
- **Pourquoi** : achats open-market C-suite = conviction (signal faible mais réel).
- **Données** : Form 4 (gratuit, adapters legacy).
- **Difficulté** : faible-moyenne.
- **Premier test** : panier d'achats insiders volontaires (hors 10b5-1) vs benchmark.
- **Risques** : ⚠️ **déjà tué en single-name (Phase 13/14)** ; bruit 10b5-1 ; faible
  signal/bruit. Déprioritisé volontairement.

### 14. News / narrative detection — P4
- **Pourquoi** : narratives émergentes déplacent les prix (reflexivity).
- **Données** : GDELT (gratuit) → vendors NLP (cher).
- **Difficulté** : élevée (NLP, point-in-time, normalisation).
- **Premier test** : un proxy d'attention/narrative sur GDELT a-t-il un pouvoir prédictif
  court terme sur des ETF sectoriels ?
- **Risques** : très bruité, timestamp/source bias, coûteux à industrialiser.

---

## Lecture stratégique

Le backlog penche délibérément vers **macro/régime, cross-asset, vol et trend sur
instruments liquides** (P1-P2) — là où le ratio robustesse/fragilité est le meilleur et où
le legacy n'avait pas creusé. Le **single-name whale** est rétrogradé (P3-P4) car déjà
réfuté. Le premier test concret sera choisi en aval (Step 45C+), une fois le socle données
P1 défini ; il suivra intégralement le [`../03_research_protocol/hypothesis_protocol.md`](../03_research_protocol/hypothesis_protocol.md).
