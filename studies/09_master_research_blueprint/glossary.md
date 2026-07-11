# Glossary

_DRAFT_V1 — 2026-06-08. Glossaire de référence du lab. Termes financiers, instruments, et
notions méthodologiques. Concis ; renvois aux études pour le détail._

## Instruments & tickers
- **QQQ** — ETF répliquant le Nasdaq-100 (tech/growth mega-cap). Proxy growth long-duration.
- **GLD** — ETF or physique. Hedge réel-rates/dollar/inflation ; défensif **imparfait** (négatif en vrai stress VIX où cash/duration courte gagnent).
- **SPY** — ETF S&P 500 (large-cap US). Benchmark equity de référence.
- **SHY / IEF / TLT** — ETF Treasuries 1-3a / 7-10a / 20a+ (duration croissante).
- **VIX** — indice de volatilité implicite 30j du SPX (« indice de la peur »).
- **ETF** — fonds coté répliquant un indice/secteur/facteur ; liquide, coûts bas.

## Notions de marché
- **Duration** — sensibilité du prix à une variation de taux ; growth = longue duration.
- **Convexity** — 2e ordre de la sensibilité prix/taux (ou convexité d'options/gamma).
- **Carry** — rendement si « rien ne bouge » (FX carry, roll commodities, term).
- **Spread (crédit)** — surcroît de rendement corporate vs souverain (OAS) ; prix du risque.
- **Yield curve** — rendements par maturité ; inversion (10y<2y) = signal récession.
- **Skew** — asymétrie de la distribution implicite (puts OTM plus chers = peur du crash).
- **Beta** — sensibilité d'un actif au marché (`cov/var`).
- **Factor** — caractéristique systématique rémunérée (value, momentum, quality, size, low-vol).
- **Drawdown** — perte depuis le dernier sommet ; mesure de douleur path-dependent.
- **Liquidity** — facilité d'entrer/sortir sans impact ; prime d'illiquidité.
- **Breadth** — largeur d'un mouvement (proportion de titres participant) ; santé d'une tendance.
- **Risk premium** — rémunération d'un risque non désiré (le socle des edges structurels).
- **Reflexivity** — boucle prix ↔ fondamentaux (Soros) ; bulles/krachs auto-entretenus.

## Volatilité & options
- **Implied vol (IV)** — volatilité extraite des prix d'options (anticipée).
- **Realized vol (RV)** — volatilité historique mesurée.
- **VRP (volatility/variance risk premium)** — IV > RV en moyenne ; prime du vendeur de vol.
- **Gamma (dealer)** — convexité du delta ; dealer long gamma = stabilisant, short = amplifiant.
- **Term structure (vol)** — courbe des IV par échéance ; contango (normal) vs backwardation (stress).

## Macro & régime
- **Net liquidity** — proxy de liquidité (WALCL − RRP − TGA) ; driver macro.
- **Breakeven inflation** — anticipation d'inflation (nominal − TIPS).
- **NFCI** — indice de conditions financières (Chicago Fed).
- **Régime** — état de marché (growth risk-on, credit stress, vol shock…) ; cf [`market_regime_framework.md`](market_regime_framework.md).

## Méthodologie
- **Point-in-time (PIT)** — donnée telle que connue à une date (`known_at`) ; anti-lookahead.
- **Vintage** — version d'une donnée révisable à une date de publication (ALFRED).
- **Lookahead** — utiliser une info non disponible à l'instant de décision (biais fatal).
- **Survivorship bias** — univers ne contenant que les survivants → faux edge.
- **Walk-forward** — validation par fenêtres glissantes train/test.
- **Overfitting** — modèle qui colle au bruit du passé ; ne généralise pas.
- **Multiple testing** — tester N hypothèses gonfle les faux positifs (→ Deflated Sharpe).
- **Sharpe / Sortino / Calmar** — performance ajustée du risque (vol / downside / maxDD).
- **Turnover / capacity / slippage** — rotation / taille max / coût d'exécution.
- **Shadow observation** — log des décisions en temps réel **sans capital** (gate avant paper).
- **Edge** — inefficience exploitable, explicable et testable (≠ corrélation, ≠ narrative).
